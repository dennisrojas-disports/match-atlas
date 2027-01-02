import time,sqlite3,json,webbrowser,os,html,csv,io
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import parse_qs,urlsplit,urlencode
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import monitor,threading
monitor.init()
monitor.binit()
monitor.finit()
monitor.iinit()
monitor.audit_init()
import sys,subprocess
bg=os.environ.get('ATLAS_BACKGROUND')=='1'
import update
def e(x):return html.escape(str(x if x is not None else '—'))
def table(head,rows):
 return '<div><table><tr>'+''.join('<th>'+e(h)+'</th>' for h in head)+'</tr>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</table></div>'
def sel(k,items,v):
 return '<select name="'+k+'" onchange="this.form.submit()">'+''.join('<option value="'+e(i)+'" '+('selected' if str(i)==v else '')+'>'+e(t)+'</option>' for i,t in items)+'</select>'
top="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Match Atlas</title><style>
*{box-sizing:border-box}body{margin:0;background:#0c1017;color:#edf3fc;color-scheme:dark;font:14px/1.5 -apple-system,BlinkMacSystemFont,Arial,sans-serif;--edge:#28313e;--muted:#a4b2c6;--mint:#64e9be}
aside{position:fixed;inset:0 auto 0 0;width:210px;background:#10161f;border-right:1px solid var(--edge);padding:24px 15px;overflow:auto}
main{margin-left:210px;padding:0 3vw 70px;max-width:1800px}
header,.row,.teams,.bar,.brand{display:flex;align-items:center;gap:12px}
header{justify-content:space-between;padding:20px 0;border-bottom:1px solid var(--edge);margin-bottom:28px}
header form{margin:0;width:min(490px,65%)}header input{width:100%;margin:0}
a,button,select,input{background:#18212e;color:#d5e1ef;border:1px solid var(--edge);font:inherit;border-radius:9px;padding:9px 13px;display:inline-block;text-decoration:none;max-width:100%;margin:3px 2px}
button,summary,select{cursor:pointer}button:hover,a:hover,.on{color:var(--mint);background:#173831;border-color:#28594b}
aside a,.brand,td a,article a{margin:0;background:none;border:0}aside a{display:block;padding:9px 12px;margin:2px 0}aside a i{display:inline-block;width:27px;font-style:normal;font-size:16px}
.brand{font-size:19px;font-weight:750;letter-spacing:-.6px;padding:0 8px 12px;color:white}
.brand svg{width:32px}
small,aside strong{display:block;font-size:11px;font-weight:650;text-transform:uppercase;letter-spacing:1.5px;color:var(--muted)}aside strong{margin:25px 12px 8px;color:#8494ab}
p{color:var(--muted);max-width:100ch;overflow-wrap:anywhere}h1,h2,h3{letter-spacing:-.035em;line-height:1.2}h1{font-size:34px;margin:6px 0}h2{margin:26px 0 13px}form,details{margin:14px 0}
summary{padding:12px 0;color:var(--mint)}div{overflow:auto}table{background:#131b26;border-collapse:collapse;width:100%;text-align:left;font-variant-numeric:tabular-nums;white-space:nowrap}td,th{padding:10px 13px;border-bottom:1px solid var(--edge)}th{background:#1c2735;color:#b8c6d9}td a{padding:3px;color:var(--mint)}td b[style]{filter:brightness(2.2)}
.row{justify-content:space-between;flex-wrap:wrap;margin-bottom:18px}.bar{overflow:auto;white-space:nowrap;padding:3px 0 10px;gap:5px}.bar a{padding:7px 13px;border-radius:24px}
section{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,310px),1fr));gap:14px}
article{background:linear-gradient(120deg,#192331,#141c28);border:1px solid #2a3646;border-radius:15px;padding:12px 16px;min-width:0}
article:hover{border-color:#547082}article a{display:block;padding:0}article a:hover{background:transparent;color:white}
article .row{margin:0 0 8px;flex-wrap:nowrap;gap:6px}article small{color:#c3cfdf}
.star{border:0;background:transparent;color:#aebccd;padding:2px 5px;margin:0;font-size:21px;line-height:1.25}.star[aria-pressed=true]{color:#ffce68}
.teams{margin:10px 0;font-size:16px;font-weight:600;letter-spacing:-.35px}.teams span{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.teams b{font-size:21px;font-variant-numeric:tabular-nums}
.teams i{width:31px;height:31px;border-radius:10px;display:grid;place-items:center;font:700 10px Arial;color:white;text-shadow:0 1px 3px #000;position:relative}.teams img{position:absolute;background:#e2e8f0;border-radius:9px;padding:2px;width:31px;height:31px;object-fit:contain}
footer{border-top:1px solid var(--edge);padding-top:10px;font-size:12px;color:var(--muted);margin-top:15px;display:flex;justify-content:space-between;gap:5px}.now{color:var(--mint)}article[data-state=in]{border-color:#32886f}
#cards article[hidden]{display:none}#filter{width:min(225px,100%)}progress{accent-color:var(--mint)}.thin{color:var(--muted);font-size:12px}
@media(max-width:800px){aside{position:static;width:100%;padding:10px;display:flex;align-items:center;white-space:nowrap;border-bottom:1px solid var(--edge)}aside strong,aside a i{display:none}.brand{padding:0 8px}.brand svg{width:24px}main{margin:0;padding:0 14px 60px}header{padding:12px 0;margin-bottom:18px}header form{width:100%}header small{display:none}h1{font-size:28px}.row{gap:6px}article{padding:10px 13px}input,select{font-size:16px}}
#menu{display:none}.controls{display:flex;gap:5px;align-items:center}.controls #filter{min-width:0;flex:1}
@media(max-width:800px){aside{display:grid;grid-template-columns:1fr auto;padding:10px 14px;gap:3px}#menu{display:block}aside a:not(.brand){display:none}aside.expanded a:not(.brand){display:block;grid-column:1/3}aside.expanded a i{display:inline-block}.controls{width:100%}.controls select{width:116px}.controls input{width:120px}.row>.controls+button{padding:6px 10px;font-size:13px}.teams span{font-size:15px}}
@media(max-width:700px){input,select{font-size:16px}td,th{padding:9px 8px}td:first-child,th:first-child{position:sticky;left:0;background:#182333;white-space:normal;min-width:105px;max-width:150px;overflow-wrap:anywhere}td details{margin:0;min-width:120px}td details[open]{width:195px}td details p{white-space:normal}td details summary{padding:9px 0}h1{font-size:28px}article{padding:12px}main{max-width:100vw}.bar{overscroll-behavior-x:contain}summary{min-height:42px}details{min-width:0}}
body{--edge:#263847;--mint:#65ebc3;--muted:#adbdcc;background:#09111b;color:#eef6ff;font-family:system-ui,sans-serif;font-variant-numeric:tabular-nums}
aside{background:#0c1622;scrollbar-width:thin;z-index:6}aside a{font-weight:520;font-size:13px;padding:8px 10px}aside a i{color:#83aec8;text-align:center;margin-right:5px;width:20px}aside .on{box-shadow:inset 3px 0 var(--mint);background:#163735}aside .on i,.brand svg{color:var(--mint)}aside strong{margin:19px 10px 6px;font-size:10px;letter-spacing:2px}
main header{margin-bottom:22px;padding:15px 0}header small{letter-spacing:.7px;text-transform:none}header input{border-radius:24px;padding-left:18px}input,select{background:#101e2c}a,button{background:#152435}a,button,input,select{transition:border-color .15s,background .15s}*:focus-visible{outline:2px solid #82caff;outline-offset:2px}
main h1{font-size:clamp(26px,3vw,36px);font-weight:720;letter-spacing:-.045em}main h2{font-size:22px}main h3{color:#c9dae9;margin-top:22px}main p{line-height:1.65}main>small,#lab>small{color:var(--mint)}main>details,.audit{border:1px solid var(--edge);border-radius:13px;background:#0e1926;padding:0 16px}main>details[open]{padding-bottom:14px}summary{font-weight:600}main article,body #lab .game{border-radius:16px;background:linear-gradient(145deg,#16273a,#0f1c2c);border:1px solid #2a4055;box-shadow:0 5px 14px #0002}main article:hover,body #lab .game:hover{border-color:#50738d}main article[data-state=in]{border-color:#38b698}main .teams span,body #lab .club{white-space:normal;overflow-wrap:anywhere;min-width:0}body #lab .club small,body #lab .player summary small{font-size:10px;letter-spacing:.75px}
main .tabs96{gap:4px;border-bottom:1px solid var(--edge);padding-bottom:12px}main .tabs96 a{margin:0;border-radius:9px;background:transparent;border-color:transparent;font-size:13px;font-weight:600;padding:9px 11px}main .tabs96 a:is(:hover,[aria-current=page]),form[action="/software"] button:first-of-type{background:var(--mint);color:#08241f}body #lab .duel{gap:10px}body #lab .stamp96{color:#86edcf}body #lab .roster[open]{border-top:1px solid var(--edge)}.find100{width:100%;margin:3px 0 8px}body #lab .roster>small{font-size:12px;text-transform:none;letter-spacing:0;font-weight:400}body #lab .metric96 .rates{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,91px),1fr));gap:7px}body #lab .rates span{display:flex;justify-content:space-between;padding:9px 7px 11px;position:relative;background:#203449;border-radius:7px;overflow:hidden;gap:4px;font-size:12px}body #lab .rates b{margin:0}body #lab .rates span:after{content:"";position:absolute;inset:auto auto 0 0;width:var(--chance,0);height:3px;background:var(--mint)}
main div:has(>table){border:1px solid var(--edge);border-radius:12px;max-height:72vh;max-width:100%;isolation:isolate;overflow:auto}main table{background:#101d2b;font-size:13px;border-spacing:0;border-collapse:separate}main th,main td{padding:11px 13px;border-bottom:1px solid #233446}main th{position:sticky;top:0;background:#1c3044;color:#d4e6f6;z-index:2;text-transform:none;letter-spacing:.2px;font-size:12px}main th:first-child{z-index:3}main tr:nth-child(even) td{background-color:#142232}main tr:hover td{background-color:#1b3347}main td a{color:#80dfcf;padding:2px 0}main [style*="#944515"]{color:#ffbd74!important}.sort100{background:none;border:0;padding:0;color:inherit;margin:0;font:inherit}.sort100:after{content:" ↕";opacity:.6}th[aria-sort=ascending] button:after{content:" ↑"}th[aria-sort=descending] button:after{content:" ↓"}.tools100{display:flex;gap:12px;align-items:center;flex-wrap:wrap;color:var(--muted);font-size:12px;margin:10px 0}.tools100 input{margin:0;max-width:70%}.omit100{display:none!important}.numbers100{display:flex;gap:10px;flex-wrap:wrap;margin:15px 0}.numbers100 div{flex:1 1 130px;border:1px solid var(--edge);background:#112334;padding:14px;border-radius:12px;color:var(--mint);font-size:22px;font-weight:650}.numbers100 small{font-size:10px;margin-bottom:4px;letter-spacing:.8px}
@media(max-width:800px){main header{margin-bottom:16px;padding:12px 0}header small{font-size:10px;max-width:84px;text-align:right}header form{flex:1}body aside.expanded a:not(.brand){grid-column:auto;white-space:normal}body aside.expanded{grid-template-columns:1fr 1fr}#menu{justify-self:end}aside .brand{white-space:nowrap;font-size:17px}aside.expanded .brand{grid-column:1}main .tabs96{flex-wrap:nowrap;overflow:auto;white-space:nowrap}main>details{padding:0 10px}main td,main th{padding:10px}body #lab .duel{gap:6px}main .row>*{min-width:0}main .bar{max-width:100%;overflow:auto}body #lab .player summary span{overflow-wrap:anywhere}}
@media(max-width:370px){body #lab .duel .code{display:none}body #lab .duel{display:flex;align-items:center}body #lab .club{flex:1}aside.expanded a i{display:none}aside .brand{font-size:15px;gap:4px}}
@media(min-width:801px){body #lab .game:only-child,body #lab .game:has(>details[open]){width:100%;max-width:820px}body #lab .roster .find100,body #lab .roster select{max-width:405px;display:block}aside a{padding:6px 8px}aside strong{margin-top:15px}}
@media(max-width:800px){body aside.expanded strong{display:block;grid-column:1/-1;margin:7px 10px 0}body aside.expanded a:not(.brand){padding:6px 5px}body main header form{width:100%}}
</style><script>
document.addEventListener('input',e=>{
 const i=e.target;if(!i.matches('.find100'))return;
 const parent=i.closest('.roster');let count=0;
 parent.querySelectorAll('.player').forEach(row=>{const hit=row.dataset.name.toLowerCase().includes(i.value.trim().toLowerCase());row.classList.toggle('omit100',!hit);if(hit)count++});
 parent.querySelector('output').textContent=count?'':'No players found';
});
document.addEventListener('keydown',e=>{if(e.key==='Escape')document.querySelector('aside.expanded #menu')?.click()});
document.addEventListener('DOMContentLoaded',()=>{
 document.querySelector('.tabs96 [aria-current]')?.scrollIntoView({block:'nearest',inline:'nearest'});
 for(const t of document.querySelectorAll('main table')){
 const rows=Array.from(t.rows),head=rows.shift();if(rows.length<8||!head.querySelector('th')||t.querySelector('input,form,[rowspan],[colspan]')||rows.some(r=>r.cells.length!==head.cells.length||r.querySelector('th')))continue;
 const box=document.createElement('div'),i=document.createElement('input'),note=document.createElement('span');
 i.type='search';i.placeholder='Filter this table';i.setAttribute('aria-label',i.placeholder);box.className='tools100';box.append(i,note);
 (t.parentElement.tagName==='DIV'&&t.parentElement.children.length===1?t.parentElement:t).before(box);
 const filter=()=>{let n=0;for(const r of rows){const hit=r.textContent.toLowerCase().includes(i.value.trim().toLowerCase());r.classList.toggle('omit100',!hit);if(hit)n++}note.textContent=n+' of '+rows.length+' rows'};
 i.oninput=filter;filter();
 Array.from(head.cells).forEach((th,j)=>{
 if(th.children.length||!th.textContent.trim())return;
 const btn=document.createElement('button');btn.type='button';btn.className='sort100';btn.textContent=th.textContent;th.replaceChildren(btn);
 btn.onclick=()=>{const dir=th.getAttribute('aria-sort')==='ascending'?-1:1;for(const h of head.cells)h.removeAttribute('aria-sort');th.setAttribute('aria-sort',dir===1?'ascending':'descending');
 const read=r=>r.cells[j].textContent.trim().replaceAll(',','');
 rows.sort((a,b)=>{const x=read(a),y=read(b),na=parseFloat(x),nb=parseFloat(y);return dir*((Number.isFinite(na)&&Number.isFinite(nb)&&na!==nb)?na-nb:x.localeCompare(y,undefined,{numeric:true}))});
 const parent=rows[0].parentElement;for(const r of rows)parent.append(r)};
 });
 }
});
</script>
"""
import re
from contextlib import closing
def shell(q,sport):
 nav='<aside><a class="brand" href="/"><svg viewBox="0 0 36 36"><path fill="#64e9be" d="M0 31 14 5h8L8 31zm13 0 11-21 12 21h-9l-3-7-4 7z"/></svg>Match Atlas</a><button id="menu" aria-expanded="false" onclick="this.setAttribute(&quot;aria-expanded&quot;,this.parentNode.classList.toggle(&quot;expanded&quot;))">Menu</button>' 
 for label,items in [('Game day',[('◉','Scores','live=all'),('☆','Watchlist','watch=1'),('◈','Prediction Lab','nbalab='+str(today83())),('◎','Soccer Lab','soccer98=all'),('◫','Performance','perf=7'),('↗','Learning Center','learning=1')]),('Archive',[('◍','Soccer','l=1'),('◈','Football','l=100'),('◉','Basketball','l=103'),('◌','Baseball','l=108'),('◇','Hockey','l=107')]),('Data &amp; tools',[('◎','Soccer Data','soccer93=all'),('▦','Coverage audit','quality=all'),('▤','Data gaps','gaps=all'),('↻','Coverage & repairs','audit=1'),('▯','Phone access','phone=1'),('↑','Update center','updates=1')])]:
  nav+='<strong>'+label+'</strong>'
  for icon,n,param in items:
   key=param.split('=')[0]
   active=(key=='nbalab' and any(k in q for k in ['props101','audit97','lab96','football91','mlb92','nhl90','hoops89'])) or (not q and key=='live') or (key in q and (key!='l' or n==sport))
   nav+='<a class="'+('on' if active else '')+'" href="?'+param+'"><i>'+icon+'</i>'+n+'</a>'
 return top+nav+'<a href="/soccer" target="_blank">Soccer tools ↗</a></aside><main><header><form><input type=search name=find aria-label="Search archive" required minlength=2 maxlength=80 placeholder="Search teams, players or leagues…" value="'+e(q.get('find',''))+'"></form><small>Local database · '+e(update.version)+'</small></header>'
def saved():
 with closing(sqlite3.connect('watch.sqlite')) as db:
  db.execute('create table if not exists pins(k text primary key,n text)')
  return dict(db.execute('select k,n from pins'))
def star(k,n,pins):
 return '<button class="star" aria-label="Watch '+e(n)+'" data-key="'+e(k)+'" data-name="'+e(n)+'" aria-pressed="'+str(k in pins).lower()+'">'+('★' if k in pins else '☆')+'</button>'
def pin_script():
 return """<script>document.addEventListener('click',async ev=>{
 let b=ev.target.closest('.star');if(!b)return;
 let yes=b.getAttribute('aria-pressed')!='true';b.disabled=true;
 try{let r=await fetch('/pin',{method:'POST',body:new URLSearchParams({token:'"""+monitor.token+"""',key:b.dataset.key,name:b.dataset.name,save:yes?'1':'0'})});if(!r.ok)throw Error();
 document.querySelectorAll('.star').forEach(x=>{if(x.dataset.key===b.dataset.key){x.textContent=yes?'★':'☆';x.setAttribute('aria-pressed',yes)}})
 if(location.search.includes('watch=1'))location.reload()
 }catch{alert('Could not save watchlist. Reload and retry.')}finally{b.disabled=false}
})</script>"""
def card(k,ev,pins,stamp,warn):
 c=ev['competitions'][0];state=c['status']['type']['state']
 teams={t['homeAway']:t for t in c['competitors']}
 uid=str(ev['id']);key=k+':'+uid
 if uid and not uid.isdigit():raise ValueError()
 name=' vs '.join(teams[s]['team']['displayName'] for s in ('away','home'))
 html='<article data-state="'+e(state)+'"><div class="row"><small>'+e(monitor.feeds[k][0])+'</small><span class="'+('now' if state=='in' else 'thin')+'">'+game_status(c)+'</span>'+(star(key,name,pins) if uid else '')+'</div>'
 url='?live='+k+'&amp;event='+uid
 if uid:html+='<a href="'+url+'">'
 for s in ('away','home'):
  t=teams[s];team=t['team'];color=team.get('color') or '33465b'
  if not re.fullmatch('[0-9a-fA-F]{6}',color):color='33465b'
  logo=team.get('logo') or ''
  img='<img alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()" src="'+e(logo)+'">' if logo.startswith('https://a.espncdn.com/') else ''
  html+='<div class="teams"><i style="background:#'+color+'">'+e((team.get('abbreviation') or team['displayName'])[:3])+img+'</i><span>'+e(team['displayName'])+'</span><b>'+e(t.get('score') if state!='pre' else '–')+'</b></div>'
 return html+'<footer><time datetime="'+e(ev['date'])+'">'+e(ev['date'][:16])+' UTC</time><span>'+('Cached · ' if warn else '')+time.strftime('%H:%M:%S',time.localtime(stamp))+(' ›' if uid else '')+'</span></footer>'+('</a>' if uid else '')+'</article>'
def slate(k,date):
 if k not in monitor.feeds or (date and not re.fullmatch('[0-9]{8}',date)):return []
 data,stamp,warn=monitor.scoreboard(k,'',date)
 pins=saved();items=[]
 for ev in data.get('events',[]):
  try:
   state=ev['competitions'][0]['status']['type']['state']
   items.append([{'in':0,'pre':1}.get(state,2),ev['date'],card(k,ev,pins,stamp,warn)])
  except (KeyError,TypeError,ValueError,IndexError):continue
 return [items,str(warn or ('League feed · scores only' if data.get('official') else ''))]
def dashboard(q):
 k=q.get('live','all')
 if k not in monitor.feeds:k='all'
 pins=saved()
 day=(monitor.datetime.date.today()-monitor.datetime.timedelta(days=1)).isoformat()
 yesterday=q.get('date')==day
 out='<div class="row"><div><small class="now">Game center</small><h1>Scoreboard</h1></div><div><a class="'+('on' if not yesterday else '')+'" href="?live='+k+'">Current slate</a><a class="'+('on' if yesterday else '')+'" href="?live='+k+'&amp;date='+day+'">Yesterday</a></div></div><div class="bar">'
 for key,label in [('all','All sports')]+[(i,t[0]) for i,t in monitor.feeds.items()]:
  out+='<a class="'+('on' if key==k else '')+'" href="?live='+key+('&amp;date='+day if yesterday else '')+'">'+label+'</a>'
 out+='</div><div class="row"><div class="controls"><select id="state" aria-label="Game status"><option value="">All games</option><option value="in">Live now</option><option value="pre">Upcoming</option><option value="post">Final</option></select><input id="filter" placeholder="Filter teams" aria-label="Filter teams"></div><button id="pause">Pause refresh</button></div><p id="note">Loading scores…</p><section id="cards"></section><p id="fault"></p><p>ESPN · Local start times · Refreshes every 30 seconds. League schedules may cover different dates. Select a star to follow a game.</p>'
 return out+"""<script>
const codes="""+json.dumps(list(monitor.feeds) if k=='all' else [k])+""", day='"""+(day.replace('-','') if yesterday else '')+"""';
let paused=false,busy=false,boards={},errors={},n=0;
const el=id=>document.getElementById(id);
function filterGames(){
 let count=0,live=0;
 for(let a of el('cards').children){
 if(a.dataset.state=='in')live++;
 a.hidden=(el('state').value&&a.dataset.state!=el('state').value)||!a.textContent.toLowerCase().includes(el('filter').value.toLowerCase());if(!a.hidden)count++}
 el('note').textContent=count+' games shown  ·  '+live+' live across selected feeds'+(n?'  ·  Loading '+n+' feeds…':'')+(paused?'  ·  Paused':'')
}
function draw(){
 let all=Object.values(boards).flat().sort((a,b)=>a[0]-b[0]||a[1].localeCompare(b[1]))
 el('cards').innerHTML=all.map(a=>a[2]).join('')
 document.querySelectorAll('time').forEach(t=>t.textContent=new Date(t.dateTime).toLocaleString(undefined,{weekday:'short',month:'short',day:'numeric',hour:'numeric',minute:'2-digit'}))
 el('fault').textContent=Object.entries(errors).filter(x=>x[1]).map(x=>x.join(' · ')).join(' / ')
 filterGames()
}
async function load(){
 if(busy||paused||document.hidden)return;busy=true;n=codes.length
 await Promise.all(codes.map(async k=>{
 try{let r=await fetch('/slate?k='+k+'&date='+day,{cache:'no-store'});if(!r.ok)throw Error();let [rows,msg]=await r.json();boards[k]=rows;errors[k]=msg}
 catch{errors[k]='Feed unavailable';boards[k]=[]}
 n--;if(!paused)draw()
 }));busy=false
}
el('state').onchange=el('filter').oninput=filterGames
el('pause').onclick=()=>{paused=!paused;el('pause').textContent=paused?'Resume refresh':'Pause refresh';filterGames();if(!paused)load()}
load();setInterval(load,30000);document.addEventListener('visibilitychange',load)
</script>"""
def watch():
 pins=saved()
 out='<small>Saved on this computer</small><h1>Watchlist</h1>'
 for key,n in pins.items():
  k,uid=key.split(':')
  url='?l='+uid if k=='league' else '?live='+k+'&amp;event='+uid
  out+='<p>'+star(key,n,pins)+'<a href="'+url+'">'+e(n)+' ↗</a></p>'
 return out if pins else out+'<p>Star a game on the scoreboard or a league in search to save it here.</p><a href="/">Browse scores</a>'
def find(db,text):
 term=text.strip()[:80]
 out='<small>Archive search</small><h1>'+e(term)+'</h1>'
 if len(term)<2:return out+'<p>Enter at least two characters.</p>'
 pins=saved()
 pattern='%'+term.replace('!','!!').replace('%','!%').replace('_','!_')+'%'
 leagues=db.execute("select id,name,sport from leagues where name like ? escape '!' or sport like ? escape '!' order by name",(pattern,pattern)).fetchall()
 out+='<h3>Leagues</h3>'+(''.join(star('league:'+str(i),n,pins)+'<a href="?l='+str(i)+'">'+e(n)+'</a>' for i,n,s in leagues) or 'No matching leagues')
 games=db.execute("select g.id,g.league,l.name,day,home,h,a,away from games g join leagues l on g.league=l.id where home like ? escape '!' or away like ? escape '!' order by day desc limit 30",(pattern,pattern)).fetchall()
 people=db.execute("select distinct g.league,l.name,p.name from player_stats p join games g on g.id=p.game join leagues l on l.id=g.league where p.name like ? escape '!' limit 50",(pattern,)).fetchall()
 out+='<h3>Players · up to 50 matches</h3>'+(''.join('<a href="?'+e(urlencode(dict(l=i,player=n,y='all')))+'">'+e(n)+' · '+e(l)+'</a>' for i,l,n in people) or 'No matching players')
 return out+'<h3>Recent team results</h3>'+(table(['Date','League','Home','Score','Away'],[[e(d),e(n),e(h),f'<a href="?l={i}&amp;g={g}&amp;y=all">{x} – {v}</a>',e(a)] for g,i,n,d,h,x,v,a in games]) if games else 'No matching games')

def game_status(c):
 st=c.get('status',{});t=st.get('type',{})
 return e(('LIVE · ' if t.get('state')=='in' else '')+(t.get('detail') or t.get('shortDetail') or t.get('description') or 'Unknown'))
def matchup(c):
 teams={t['homeAway']:t for t in c['competitors']}
 def team(s):
  t=teams[s];return e(t['team']['displayName'])+' <b>'+e(t.get('score','') if c.get('status',{}).get('type',{}).get('state')!='pre' else '')+'</b>'
 return team('away')+' &nbsp; at &nbsp; '+team('home')
def details(b):
 c=b['header']['competitions'][0]
 out='<article style="margin-top:16px"><small class="now">'+game_status(c)+'</small><h2>'+matchup(c)+'</h2></article>'
 teams=b.get('boxscore',{}).get('teams',[])
 if len(teams)==2:
  stats=[{z.get('label') or z.get('name'):z.get('displayValue') for z in t.get('statistics',[]) if z.get('displayValue') is not None} for t in teams]
  if stats[0]:out+='<h3>Team comparison</h3>'+table(['Metric']+[t['team'].get('displayName','Team') for t in teams],[[e(key),e(stats[0][key]),e(stats[1].get(key))] for key in stats[0]])
 groups={}
 for team,group,p,d in monitor.boxlines(b):
  name=p['athlete'].get('displayName')
  role='Starter' if p.get('starter') else ''
  if c['status']['type']['state']=='in' and p.get('onCourt') is True:role+=' · On court'
  groups.setdefault((team['displayName'],group),[]).append((name,role,d))
 for t in b.get('rosters',[]):
  for p in t.get('roster',[]):
   role='Starter' if p.get('starter') else 'Reserve'
   if p.get('subbedIn'):role+=' · Entered'
   if p.get('subbedOut'):role+=' · Off'
   d={z['abbreviation']:z.get('displayValue') for z in p.get('stats',[]) if z.get('abbreviation')}
   groups.setdefault((t['team']['displayName'],t.get('formation','')),[]).append((p['athlete']['displayName'],role,d))
 if not groups:out+='<p>Player data unavailable for this event.</p>'
 for (team,group),lines in groups.items():
  keys=list(dict.fromkeys(k for _,_,d in lines for k in d))
  out+='<h3>'+e(team)+' · '+e(group)+'</h3>'+table(['Player','Role']+keys,[[e(n),e(r)]+[e(d.get(k)) for k in keys] for n,r,d in lines])
 events=b.get('keyEvents') or b.get('plays') or []
 if events:out+='<h3>Latest events</h3>'+table(['Period','Clock','Event'],[[e(z.get('period',{}).get('number')),e(z.get('clock',{}).get('displayValue')),e(z.get('text') or z.get('type',{}).get('text'))] for z in reversed(events[-30:])])
 return out
def livepage(q):
 k=q.get('live');uid=q.get('event','')
 if k not in monitor.feeds or not re.fullmatch('[0-9]{5,14}',uid):return '<p>Invalid event.</p>'
 b,stamp,warning=monitor.scoreboard(k,uid)
 if not b:return '<p>Game unavailable · '+e(warning)+'</p>'
 try:
  c=b['header']['competitions'][0]
  active=c['status']['type']['state']!='post'
  names=' vs '.join(t['team']['displayName'] for t in c['competitors'])
  out='<div class="row"><small>'+e(monitor.feeds[k][0])+' · '+e(time.strftime('%b %d, %H:%M:%S',time.localtime(stamp)))+'</small>'+star(k+':'+uid,names,saved())+'</div>'
  if active:
   if 'hold' not in q:out+='<meta http-equiv="refresh" content="30">'
   out+='<a href="?live='+k+'&amp;event='+uid+('&amp;hold=1">Pause refresh' if 'hold' not in q else '">Resume refresh')+'</a>'
  if warning:out+='<p>'+e(warning)+'</p>'
  return out+details(b)
 except (KeyError,IndexError,TypeError,AttributeError):return '<p>Incomplete game data.</p>'
def gapview(db,q,action):
 out='<a href="?quality=all">Open coverage audit</a><h2>Player and team coverage</h2>'+action('mend','Retry up to 100 games')+ (action('stopmend','Disable automatic repairs') if monitor.Path('repairs.enabled').exists() else action('automend','Enable automatic repairs'))
 out+='<p>'+e(monitor.repair_status)+'</p><p>Checks both team records and minimum player counts for stored games. This does not verify the full schedule. Targeted retries use ESPN summaries for basketball and NHL game reports. Other sports use their existing sync tools. Automatic retries revisit each game after seven days.</p>'
 if monitor.repair_guard.locked():out+='<meta http-equiv="refresh" content="12">'
 notes=dict(db.execute('select game,note from attempts')) if db.execute("select 1 from sqlite_master where name='attempts'").fetchone() else {}
 report=[]
 for i,n,num in db.execute("select l.id,l.name,count(*) from leagues l join games g on l.id=g.league group by l.id order by l.sport,l.name"):
  if q['gaps']!='all' and str(i)!=q['gaps']:continue
  gaps=monitor.missing(db,i);pct=100*(num-len(gaps))/num
  color='#076446' if pct>=99.5 else '#926100' if pct>=95 else '#ab2323'
  report.append(['<a href="?gaps='+str(i)+'">'+e(n)+'</a>',num,len(gaps),f'<b style="color:{color}">{pct:.2f}%</b>'])
  if q['gaps']!='all':
   off=min(len(gaps),int(q.get('offset','0'))) if monitor.re.fullmatch('[0-9]{1,7}',q.get('offset','0')) else 0
   minimum=16 if i==107 else 9 if i==108 else 5 if 103<=i<=106 else 11 if i<100 else 1
   out+=f'<p><a href="?gaps=all">All leagues</a> · {e(n)} · minimum {minimum} players per side and two team records</p>'
   out+=table(['Date','Game','Home players','Away players','Teams','Last retry'],[[e(d),f'<a href="?l={i}&amp;g={g}&amp;y=all">'+e(h+' vs '+a)+'</a>',ph,pa,nt,e(notes.get(g))] for g,_,d,h,a,x,y,s,ph,pa,nt in gaps[off:off+100]])
   if off+100<len(gaps):out+=f'<a href="?gaps={i}&amp;offset={off+100}">Next 100</a>'
 return out+table(['League','Stored games','Gaps','Coverage'],report)

def audit_report(db,q,action):
 pick=q.get('quality','all')
 if pick!='all' and not re.fullmatch('[0-9]{1,3}',pick):pick='all'
 selected=None if pick=='all' else int(pick)
 out='<small>Data quality · stored games</small><h1>Coverage audit</h1><p>Recent includes seasons starting in 2021–2026. Calendar-year competitions use the same range. Reference files count completed results only. A dash means no comparison. Unmatched rows may reflect spelling, dates or playoffs.</p>'
 scope=q.get('span','recent')
 out+='<a href="?quality=all">All competitions</a><a href="?quality='+pick+'&amp;span=recent">Recent</a><a href="?quality='+pick+'&amp;span=all">All years</a>'
 if selected is None or selected in monitor.benchmarks:
  out+='<article><h3>Independent soccer check</h3><p>Football-Data.co.uk · '+('20 leagues' if selected is None else 'Selected league')+' · 2021–22 to 2026–27. Compare opens the match database read-only. It checks unfinished seasons first, then refreshes saved reports. Enrich fills missing team metrics for matched games. Restore also adds past results through 2025–26 when club names resolve or a season is empty. No player lines are generated. A backup runs before either repair.</p>'
  out+=action('ref-'+pick,'Compare fixtures')+action('fill-'+pick,'Enrich team stats')+action('restore-'+pick,'Restore past games and enrich')+'<p>'+e(monitor.audit_status)+'</p></article>'
 if monitor.audit_guard.locked():out+='<meta http-equiv="refresh" content="10">'
 dates="" if scope=='all' else " and substr(g.season,1,4) between '2021' and '2026'"
 allrows=[];issues=[];older=0
 def ratio(n,t):
  if not t:return '—'
  val=n*100/t
  color='#64e9be' if val>=99.5 else '#ffc666' if val>=95 else '#ff938b'
  return f'<span style="color:{color}">{n:,} · {val:.1f}%</span>'
 for i,name,sport in db.execute('select id,name,sport from leagues order by sport,name'):
  if selected!=None and selected!=i:continue
  minimum=16 if i==107 else 9 if i==108 else 5 if 103<=i<=106 else 11 if i<100 else 1
  data={}
  for season,num,first,last,teams,players,xg,starters in db.execute("""select season,count(*),min(day),max(day),
   sum((select count(distinct side) from team_stats where game=+g.id and stats not in ('{}',''))=2),
   sum((select count(*) from player_stats where game=+g.id and side='H')>=? and (select count(*) from player_stats where game=+g.id and side='A')>=?),
   sum(case when g.league<76 then (select count(distinct side) from team_stats where game=+g.id and stats like '%"xG":%')=2 else 0 end),
   sum(case when g.league<76 then (select count(distinct side) from player_stats where game=+g.id and stats like '%"Starter":%')=2 else 0 end)
   from games g where league=? """+dates+' group by season',(minimum,minimum,i)):
   data[str(season)]=(num,first,last,teams,players,xg,starters)
  refs=monitor.audit_files(db,i)
  if selected is not None:
   out+='<h2>'+e(name)+'</h2><p>Player minimum · '+str(minimum)+' records per side. Starter flags and xG show field presence on both sides. They do not certify complete lineups or model quality.</p>'
   if i in monitor.benchmarks:out+='<p>Reference · <a href="https://www.football-data.co.uk/data.php" target="_blank" rel="noreferrer">Football-Data.co.uk</a> · '+monitor.benchmarks[i]+'</p>'
   out+='<p>Local source labels · '+e(', '.join(str(z[0]) for z in db.execute("select distinct substr(source,1,instr(source||' ',' ')-1) from games where league=? limit 12",(i,))))+'</p>'
  if i in monitor.benchmarks:
   for yr in range(2021,2027):data.setdefault(f'{yr}-{(yr+1)%100:02}',(0,None,None,0,0,0,0))
  if selected is None:
   vals=list(data.values())
   data={'Overview':(sum(z[0] for z in vals),min((z[1] for z in vals if z[1]),default=None),max((z[2] for z in vals if z[2]),default=None),*[sum(z[j] for z in vals) for j in range(3,7)])}
  for season,(num,first,last,teams,players,xg,starters) in sorted(data.items(),reverse=True):
   label='<a href="?quality='+str(i)+'&amp;span='+e(scope)+'">'+e(name)+'</a>' if selected is None else '<a href="?l='+str(i)+'&amp;y='+e(season)+'">'+e(season)+'</a>'
   subset=list(refs.values()) if selected is None else [refs[season]] if season in refs else []
   good=[v for _,v in subset if 'total' in v]
   status='Unchecked' if i in monitor.benchmarks and not subset else '—'
   if good:
    status=f"{sum(v['matched'] for v in good):,} / {sum(v['total'] for v in good):,}"
    if selected is None:status+=f' · {len(good)}/6 seasons'
    else:
     v=good[0];status+=' · through '+e(v['latest'])
     issues.extend([[e(season)]+[e(x) for x in r]] for r in v['issues'])
   if len(good)<len(subset):status+=' · unavailable'
   row=[label,num,ratio(teams,num),ratio(players,num),ratio(xg,num) if i<76 else '—',ratio(starters,num) if i<76 else '—',e(first),e(last),status]
   if selected is not None:row+=[e(subset[0][0]) if subset else '—',e(subset[0][1].get('error','')) if subset else '']
   allrows.append(row)
 out+='<p>Open a competition for season totals and exceptions. Team and player columns measure stored games only. Reference counts cover the six recent seasons even in All years. Other competitions remain unverified.</p>'
 out+=table(['League' if selected is None else 'Season','Games','Both teams','Player minimum','Soccer xG','Starter flags','First','Latest','Matched / reference']+([] if selected is None else ['Checked','Error']),allrows)
 if issues:
  page=int(q['pg']) if re.fullmatch('[0-9]{1,5}',q.get('pg','')) else 0
  out+='<h3>'+str(len(issues))+' unmatched records · both sources</h3>'+table(['Season','Day','Home','Away','H','A','Reason'],issues[page*100:page*100+100])
  if page:out+=f'<a href="?quality={pick}&amp;pg={page-1}">Previous</a>'
  if (page+1)*100<len(issues):out+=f'<a href="?quality={pick}&amp;pg={page+1}">Next</a>'
 return out

import math,datetime,collections
def nba_model(rows):
 elo=collections.defaultdict(float);hist=collections.defaultdict(list)
 def features(d,h,a):
  def team(n):
   games=hist[n]
   avg=lambda count:sum(x for _,x in games[-count:])/max(count,len(games[-count:]))
   return [elo[n]/150,avg(25)/10,avg(6)/10,float(bool(games) and (d-games[-1][0]).days==1)]
  return [1]+[v-w for v,w in zip(team(h),team(a))]
 def prob(w,x):
  return 1/(1+math.exp(-sum(v*a for v,a in zip(w,x))))
 train=[];test=[];season=''
 for day,block in __import__('itertools').groupby(sorted(rows),key=lambda z:z[0]):
  d=datetime.date.fromisoformat(day);games=list(block)
  if games[0][1]!=season:
   season=games[0][1]
   for n in elo:elo[n]*=.65
   hist.clear()
  for _,s,h,a,x,y in games:
   if x==y:continue
   target=train if day<'2024-07-01' else test
   target.append((features(d,h,a),int(x>y),day))
  for _,s,h,a,x,y in games:
   if x==y:continue
   change=20*((x>y)-1/(1+10**((elo[a]-elo[h]-65)/400)))
   elo[h]+=change;elo[a]-=change
   hist[h].append((d,x-y));hist[a].append((d,y-x))
 if len(train)<3500 or len(test)<2200:raise ValueError('Sync NBA history first. Three training seasons and two test seasons are required.')
 w=[0.]*5
 for _ in range(55):
  grad=[0.]*5
  for vec,t,_ in train:
   err=t-prob(w,vec)
   for j,v in enumerate(vec):grad[j]+=err*v
  w=[v+.8*(g/len(train)-.003*v) for v,g in zip(w,grad)]
 base=sum(t for _,t,_ in train)/len(train)
 scores=[(prob(w,v),t,day) for v,t,day in test]
 def predict(day,h,a):
  return prob(w,features(datetime.date.fromisoformat(day),h,a))
 return predict,scores,base,hist,len(train)
def nba_games(c,day):
 return c.execute("select day,season,home,away,h,a from games where league=103 and day>='2021-10-01' and day<? and h>0 and a>0 and h!=a order by day",(day,)).fetchall()
def nba_pair(ev):
 t={x['homeAway']:x for x in ev['competitions'][0]['competitors']}
 return t['home']['team']['displayName'],t['away']['team']['displayName']
nba_first={'401910211': ['2026-12-30T00:00Z', 'Atlanta Hawks', 'Chicago Bulls', 0.651157], '401910212': ['2026-12-30T00:00Z', 'Charlotte Hornets', 'Orlando Magic', 0.473173], '401910213': ['2026-12-30T00:00Z', 'Indiana Pacers', 'LA Clippers', 0.716536], '401910214': ['2026-12-30T01:00Z', 'Dallas Mavericks', 'Miami Heat', 0.567655], '401910215': ['2026-12-30T01:00Z', 'Memphis Grizzlies', 'San Antonio Spurs', 0.371162], '401910216': ['2026-12-30T01:00Z', 'Oklahoma City Thunder', 'Milwaukee Bucks', 0.864102], '401910217': ['2026-12-30T03:00Z', 'Portland Trail Blazers', 'Brooklyn Nets', 0.677633], '401910218': ['2026-12-30T03:00Z', 'Sacramento Kings', 'Philadelphia 76ers', 0.263963], '401910219': ['2026-12-30T03:30Z', 'Los Angeles Lakers', 'Houston Rockets', 0.540262]}
nba_time='2026-12-29T23:05:35+00:00'
import random,statistics,itertools
v2lock=threading.Lock()
v2cache={}
cities=dict(zip('Hawks Celtics Nets Hornets Bulls Cavaliers Mavericks Nuggets Pistons Warriors Rockets Pacers Clippers Lakers Grizzlies Heat Bucks Timberwolves Pelicans Knicks Thunder Magic 76ers Suns Blazers Kings Spurs Raptors Jazz Wizards'.split(),[(34,-84),(42,-71),(41,-74),(35,-81),(42,-88),(41,-82),(33,-97),(40,-105),(42,-83),(38,-122),(30,-95),(40,-86),(34,-118),(34,-118),(35,-90),(26,-80),(43,-88),(45,-93),(30,-90),(41,-74),(35,-98),(28,-81),(40,-75),(33,-112),(46,-123),(39,-121),(29,-98),(44,-79),(41,-112),(39,-77)]))
def miles(a,b):
 x,y=cities.get(a.split()[-1],(0,0));u,v=cities.get(b.split()[-1],(0,0))
 return 69*math.hypot(x-u,(y-v)*math.cos(math.radians((x+u)/2))) if x*u else 0
def sigmoid(x):return 1/(1+math.exp(-max(-30,min(30,x))))
def mean(xs):
 xs=list(xs);return sum(xs)/max(1,len(xs))
def v2fit(train):
 # Fit on two seasons, estimate probability scale on the third.
 cut=sum(d<'2023-07-01' for d,x,y in train)
 X=[list(x.values()) for d,x,y in train];Y=[y for d,x,y in train]
 stats=[(mean(c),max(.00001,statistics.pstdev(c))) for c in zip(*X[:cut])]
 def norm(x):return [1]+[max(-3,min(3,(v-m)/s)) for v,(m,s) in zip(x,stats)]
 Z=list(map(norm,X));w=[0.]*len(Z[0])
 def linear(z):return sum(a*b for a,b in zip(z,w))
 cols=list(zip(*Z[:cut]))
 for _ in range(48):
  err=[y-sigmoid(linear(z)) for y,z in zip(Y,Z[:cut])]
  w=[v+.19*(sum(a*b for a,b in zip(c,err))/cut-(.045*v if j else 0)) for j,(v,c) in enumerate(zip(w,cols))]
 # Gradient boosting with binary splits and logistic residuals.
 bins=[[int(x>0) for x in c] for c in cols]
 trees=[];logits=[0.]*cut
 for _ in range(42):
  residual=[y-sigmoid(p) for y,p in zip(Y,logits)]
  total=sum(residual);best=-1
  for j,col in enumerate(bins):
   n=sum(col);r=sum(a for a,b in zip(residual,col) if b)
   gain=r*r/(n+20)+(total-r)**2/(cut-n+20)
   if gain>best:best=gain;tree=(j,.48*(total-r)/(cut-n+20),.48*r/(n+20))
  trees.append(tree);j,l,r=tree
  logits=[p+(r if b else l) for p,b in zip(logits,bins[j])]
 def boosted(z):return sum(r if z[j]>0 else l for j,l,r in trees)
 val=[(linear(z),boosted(z),y) for z,y in zip(Z[cut:],Y[cut:])]
 def loss(ab):
  a,b=ab
  return sum((sigmoid(a*p+b*q)-y)**2 for p,q,y in val)
 a,b=min(((i/10,j/10) for i in range(4,15) for j in range(9)),key=loss)
 def predict(x):
  z=norm(x.values());terms=[a*u*v for u,v in zip(w,z)]
  for j,l,r in trees:terms[j]+=b*(r if z[j]>0 else l)
  return sigmoid(sum(terms)),sigmoid(linear(z)),sigmoid(boosted(z)),dict(zip(['Home / baseline']+list(x),terms))
 return predict,a,b

import unicodedata
import functools
@functools.lru_cache(maxsize=6000)
def norm78(n):
 return re.sub('[^a-z]','',unicodedata.normalize('NFKD',n.lower()))
def player78(games,extras,logs):
 strength=collections.defaultdict(float);talent=collections.defaultdict(float)
 season=None;history=collections.defaultdict(list);out=[]
 def profile(t,rep):
  games=history[t][-25:]
  counts=collections.Counter();mins=collections.Counter()
  for game in games:
   for p in game:
    n=norm78(p[1]);counts[n]+=1;mins[n]+=p[2]
  status={norm78(n):v for n,v in rep.items()}
  delta=0;raw=0;recent=0;absent=0
  for n,m in mins.items():
   prior=m/len(games)
   prob={'Out':0,'Doubtful':.1,'Questionable':.5,'Day-To-Day':.5,'Available':1,'Probable':.9}.get(status.get(n))
   target=prior if prob is None else prob*m/counts[n]
   delta+=(target-prior)*(talent[n]+1)/48
   raw+=target*talent[n]/48
   recent+=prior*talent[n]/48
   absent+=(target-prior)*max(0,talent[n])/48
  return [delta,raw,recent,absent]
 def live(h,o,reps):
  return [a-b for a,b in zip(profile(h,reps[0]),profile(o,reps[1]))]+[strength[h]-strength[o]]
 for day,group in itertools.groupby(games,key=lambda g:g[0]):
  block=list(group)
  if season!=block[0][1]:
   season=block[0][1]
   for k in strength:strength[k]*=.65
   for k in talent:talent[k]*=.85
   history.clear()
  for _,_,h,o,f,b,i in block:
   rep=extras.get(i,[None])[0]
   out.append(live(h,o,rep[2:] if rep else [{},{}]))
  for _,_,h,o,f,b,i in block:
   err=max(-18,min(18,f-b))-2.1-strength[h]+strength[o]
   strength[h]+=.045*err;strength[o]-=.045*err
   for t,side,sign in [(h,'H',1),(o,'A',-1)]:
    ps=logs[i,side];history[t].append(ps)
    for p in ps:
     _,name,m,_,pts,reb,ast,pm,fga,fta,to,threes,stl,blk=p
     n=norm78(name);uses=fga+.44*fta+to
     residual=pts+.48*reb+.8*ast+1.6*stl+.9*blk-.85*uses-.18*m
     talent[n]+=.032*(residual-.1*m*talent[n])+.009*(pm-sign*(f-b)*m/48)
 return out,live
import base64,zlib,hashlib
def history78(store):
 store.execute('create table if not exists nba_pretip_v21(uid text primary key,tip integer,reported integer,home text,away text,home_metrics text,away_metrics text)')
 if store.execute('select count(*) from nba_pretip_v21').fetchone()[0]!=7087:
  raw=update.download('releases/7.7.1/history.json')
  if hashlib.sha256(raw).hexdigest()!='80b8ccd08c867064f8103132846c15259e57550896a0cbdfce2e9e8ccf5bf398':raise ValueError('NBA archive checksum mismatch')
  rows=[]
  for s in json.loads(raw):
   for uid,(rep,box) in json.loads(zlib.decompress(base64.b64decode(s))).items():
    start,stamp,h,o=rep or (None,None,{},{})
    if stamp and stamp>=start:raise ValueError('Invalid report time')
    if stamp and start-stamp<900:stamp,h,o=None,{},{}
    rows.append((uid,start,stamp,json.dumps(h),json.dumps(o),json.dumps(box[0]),json.dumps(box[1])))
  if len(rows)!=7087:raise ValueError('Incomplete NBA archive')
  with store:store.executemany('insert or replace into nba_pretip_v21 values(?,?,?,?,?,?,?)',rows)
 return {uid:([tip,stamp,json.loads(h),json.loads(o)] if stamp and tip-stamp>=900 else None,None) for uid,tip,stamp,h,o in store.execute('select uid,tip,reported,home,away from nba_pretip_v21')}

def calc78(p,z):
 base=.75*math.log(p/(1-p))+.25*(z[4]+2.1)/6
 return sigmoid(base+.03683851*z[1]+.10681566*z[3])

def build78(db,store,games,logs,results):
 data=history78(store)
 extras={i:data[src.split()[-1]] for i,src in db.execute('select id,source from games where league=103') if src and src.split()[-1] in data}
 Z,live=player78(games,extras,logs)
 hist=[];old=[];covered=0
 for (d,s,h,o,f,b,i),z,(p,y,day) in zip(games[-len(results):],Z[-len(results):],results):
  if d!=day or y!=(f>b):raise ValueError('NBA dates or outcomes differ')
  if '2025-07-01'<=d<='2026-12-28':
   covered+=int(bool(extras.get(i,[None])[0]))
   hist.append((calc78(p,z),y,d));old.append((p,y,d))
 return live,hist,old,covered

def save78(store,uid,start,h,o,day,p,data,stamp,live,ready):
 now=datetime.datetime.now(datetime.timezone.utc)
 tip=datetime.datetime.fromisoformat(start.replace('Z','+00:00'))
 # ESPN's current list is only relevant to today's games.
 valid=now.astimezone(east83).date().isoformat()==day and 0<(tip-now).total_seconds()<=43200 and stamp!='Unavailable' and datetime.datetime.fromisoformat(stamp.replace('Z','+00:00'))<=now
 reps=[data.get(t,{}) for t in (h,o)] if valid else [{},{}]
 both=valid and all(t in data for t in (h,o))
 if not both and store.execute('select 1 from nba_forecast21 where uid=? and both=1',(uid,)).fetchone():return
 base=calc78(p,live(h,o,[{},{}]))
 prob=calc78(p,live(h,o,reps)) if both else base
 with store:
  when=datetime.datetime.now(datetime.timezone.utc)
  if when<tip and ready(uid,start,h,o):
   store.execute('insert or ignore into nba_forecast21 values(?,?,?,?,?,?,?,?,?)',(uid,day,start,when.isoformat(),prob,base,stamp if valid else 'missing',int(both),json.dumps(reps)))
def card78(store,uid,h,o,x,y):
 first=store.execute('select created,prob from nba_forecast21 where uid=? order by created limit 1',(uid,)).fetchone()
 if not first:return ''
 created,p,base,stamp,both,rep=store.execute('select created,prob,baseline,stamp,both,reports from nba_forecast21 where uid=? order by created desc limit 1',(uid,)).fetchone()
 state='Awaiting final' if x is None else ('Correct' if (x>y)==(p>=.5) else 'Miss')
 change=f'Availability moved home by {(p-base)*100:+.1f} percentage points · ESPN {e(stamp)}' if both else 'Incomplete feed or outside same-day window · using team and rotation baseline'
 return f'<article style="border-left:4px solid var(--mint)"><small>V2.1 · {state} · latest pregame snapshot {e(created[:16])} UTC</small><h3>{e(o)} {1-p:.1%} at {e(h)} {p:.1%}</h3><p>First home estimate {first[1]:.1%} · without status adjustments {base:.1%}. {change}.</p><details><summary>Inputs at forecast time</summary><p>V2 team features, opponent-adjusted margins capped at 18, and a 25-game rotation weighted by prior scoring, shooting volume, assists, rebounds, defensive plays, turnovers and plus/minus. Missing names keep their recent average. Status assumptions for playing are 0% out, 10% doubtful, 50% questionable or day-to-day, 90% probable and 100% available.</p>'+''.join('<p>'+e(t)+' · '+(', '.join(e(k)+' '+e(v) for k,v in r.items()) or 'No entries received')+'</p>' for t,r in zip((h,o),json.loads(rep)))+'</details></article>'

def v2build(db,day,rows,store):
 key=(day,len(rows),rows[-1],os.stat('atlas.sqlite').st_mtime_ns,os.stat('atlas.sqlite-wal').st_mtime_ns if os.path.exists('atlas.sqlite-wal') else 0)
 with v2lock:
  if key in v2cache:return v2cache[key]
  games=list(db.execute("select day,season,home,away,h,a,id from games where league=103 and day>='2021-10-01' and day<? and h>0 and a>0 and h!=a order by day,season,home,away,h,a",(day,)))
  if [g[:-1] for g in games]!=sorted(rows):raise ValueError('Sync basketball to include all finals and box scores.')
  teams={};players=collections.defaultdict(list)
  def num(s,k):
   try:return float(s.get(k) or 0)
   except (ValueError,TypeError):return 0.
  for i,side,raw in db.execute("select game,side,stats from team_stats where game in (select id from games where league=103 and day<?)",(day,)):
   teams[i,side]=json.loads(raw)
  for i,side,pid,name,raw in db.execute("select game,side,player_id,name,stats from player_stats where game in (select id from games where league=103 and day<?)",(day,)):
   s=json.loads(raw);m=num(s,'Min')
   if m>0:players[i,side].append((str(pid).split(':')[-1],name,m,str(s.get('Starter')).lower()=='true',*[num(s,k) for k in ('PTS','REB','AST','PlusMinus','FGA','FTA','TO','3PM','STL','BLK')]))
  hist=collections.defaultdict(list);elo=collections.defaultdict(float);season=None;train=[];test=[]
  def side(t,venue,d):
   g=hist[t];recent=g[-15:];days=[(d-r[0]).days for r in g[-8:]]
   x={'Elo':elo[t],'Rest':min(days[-1],5) if days else 5,'Back to back':int(1 in days),'Games in 4 days':sum(k<=3 for k in days),'Games in 6 days':sum(k<=5 for k in days),'Travel miles':miles(g[-1][1],venue) if days and days[-1]<6 else 0}
   for n in (3,5,6,10,15,25,100):
    x['Margin '+(str(n) if n<100 else 'season')]=sum(r[2] for r in g[-n:])/max(min(n,5),len(g[-n:]))
   x['Venue form']=mean(r[2] for r in g if (t==venue)==(r[1]==t))
   x['Opponent Elo']=mean(r[3] for r in recent)
   x['Volatility']=statistics.pstdev([r[2] for r in recent]) if len(recent)>3 else 0
   for k in ('Efficiency','Allowed','eFG','Opp eFG','Three rate','FT rate','Turnover rate','Forced TO','Rebound share','Assists','Paint','Transition','Bench points','Starter load','Top scorer share','Possessions'):
    x[k]=mean(r[4][k] for r in recent if k in r[4])
   x['Rotation continuity']=mean(len(g[-1][5]&r[5]) for r in g[-6:-1])
   return x
  def features(d,h,a):
   u,v=side(h,h,d),side(a,h,d)
   x={k:u[k]-v[k] for k in u}
   x['Shooting matchup']=u['Three rate']*v['Opp eFG']-v['Three rate']*u['Opp eFG']
   x['Pressure matchup']=u['Forced TO']*v['Turnover rate']-v['Forced TO']*u['Turnover rate']
   return x
  gaps=0
  for day0,group in itertools.groupby(games,key=lambda r:r[0]):
   block=list(group);d=datetime.date.fromisoformat(day0)
   if season!=block[0][1]:
    season=block[0][1];hist.clear()
    for t in elo:elo[t]*=.65
   for _,_,h,a,f,b,i in block:
    (train if day0<'2024-07-01' else test).append((day0,features(d,h,a),int(f>b)))
   for _,_,h,a,f,b,i in block:
    change=20*((f>b)-sigmoid((elo[h]-elo[a]+65)*math.log(10)/400))
    for t,o,s,j,m in [(h,a,'H','A',f-b),(a,h,'A','H',b-f)]:
     ps=players[i,s];vs=players[i,j];z=teams.get((i,s),{});q=teams.get((i,j),{})
     def val(k):return num(z,k)
     def opp(k):return num(q,k)
     def possessions(fn):return fn('FGA')+.44*fn('FTA')+fn('TO')
     metrics={}
     if min(val('FGA'),opp('FGA'))>0 and len(ps)>=5:
      # Offensive rebounds unavailable. Estimate from missed field goals.
      poss=(possessions(val)+possessions(opp)-.24*(val('FGA')+opp('FGA')-val('FGM')-opp('FGM')))/2
      poss=max(60,poss)
      metrics=dict(zip(('Efficiency','Allowed','eFG','Opp eFG','Three rate','FT rate','Turnover rate','Forced TO','Rebound share','Assists','Paint','Transition','Bench points','Starter load','Top scorer share','Possessions'),[100*val('PTS')/poss,100*opp('PTS')/poss,(val('FGM')+.5*val('3PM'))/val('FGA'),(opp('FGM')+.5*opp('3PM'))/opp('FGA'),val('3PA')/val('FGA'),val('FTA')/val('FGA'),val('TO')/poss,opp('TO')/poss,val('REB')/max(1,val('REB')+opp('REB')),val('AST'),val('Paint'),val('FastBreak'),sum(p[4] for p in ps if not p[3]),sum(p[2] for p in ps if p[3]),max(p[4] for p in ps)/max(1,val('PTS')),poss]))
     else:gaps+=1
     hist[t].append((d,h,m,elo[o],metrics,{p[0] for p in ps if p[3]},ps,f+b,[sum(v) for v in zip(*(vector80(p) for p in vs))]))
    elo[h]+=change;elo[a]-=change
  predict,a,b=v2fit(train)
  results=[(predict(x)[0],y,d) for d,x,y in test]
  def run(h,o):return predict(features(datetime.date.fromisoformat(day),h,o))
  try:v21=build78(db,store,games,players,results)
  except Exception as exc:return run,hist,results,a,b,gaps,str(exc)
  v2cache.clear();v2cache[key]=(run,hist,results,a,b,gaps,v21)
  return v2cache[key]

injcache={}
def v2injuries():
 import urllib.request
 if time.time()-injcache.get('at',0)<55:return injcache['value']
 with urllib.request.urlopen('https://site.api.espn.com/apis/site/v2/sports/basketball/nba/injuries',timeout=5) as response:
  feed=json.loads(response.read(6000000))
 stamp=feed['timestamp']
 if not -120<=time.time()-datetime.datetime.fromisoformat(stamp.replace('Z','+00:00')).timestamp()<3600:raise ValueError('Old injury feed')
 data={t['displayName']:{i['athlete']['displayName']:i['status'] for i in t['injuries']} for t in feed['injuries']}
 injcache.update(at=time.time(),value=(data,stamp))
 return data,stamp

def rotation(g,report,question=False):
 # Baseline minutes include missed games so established absences have little effect.
 logs=collections.defaultdict(list)
 for r in g[-10:]:
  for p in r[6]:logs[p[1]].append(p)
 active={p[1] for r in g[-5:] for p in r[6]}
 def total(n,k):return sum(p[k] for p in logs[n])
 mins={n:total(n,2)/min(len(g),10) for n in sorted(active)}
 def allocate(exclude):
  pool={n:v for n,v in mins.items() if n not in exclude}
  for _ in range(12):
   if not pool:break
   scale=240/sum(pool.values())
   pool={n:min(v*scale,40,mean(p[2] for p in logs[n])+9) for n,v in pool.items()}
  return pool
 unavailable={n for n,s in report.items() if s.lower() in ('out','suspended','doubtful') or (question and s.lower() in ('day-to-day','questionable'))}
 base=allocate(set());adjust=allocate(unavailable)
 impact=0;proj=[]
 for n,m in adjust.items():
  def rate(k):return total(n,k)/total(n,2)
  proj.append((n,m,mean(p[3] for p in logs[n]),*[rate(k)*m for k in (4,5,6,11,12,13)],(rate(8)+.44*rate(9)+rate(10))*m))
 for n in mins:
  delta=adjust.get(n,0)-base[n]
  impact+=delta*total(n,7)/(total(n,2)+300)
 return sorted(proj,key=lambda p:-p[1]),max(-6,min(6,impact)),sum(adjust.values())

def v2detail(h,o,games,result,data,stamp,uid):
 p,linear,tree,terms=result
 import statistics as st
 z=st.NormalDist().inv_cdf(max(.001,min(.999,p)))
 rng=random.Random(uid)
 total=mean(r[7] for t in (h,o) for r in games[t][-15:])
 sigma=max(10,min(18,mean(st.pstdev([r[2] for r in games[t][-25:]]) for t in (h,o))))
 margin=z*sigma
 sims=sorted(rng.gauss(margin,sigma) for _ in range(5000))
 out=f'<p>Estimated score · {e(o)} {(total-margin)/2:.1f} at {e(h)} {(total+margin)/2:.1f} · total {total:.1f}. Home margin {margin:+.1f}, simulated middle 80% {sims[500]:+.0f} to {sims[4499]:+.0f}.</p>'
 out+=f'<p>Home estimates · logistic {linear:.1%} · boosted splits {tree:.1%} · calibrated V2 {p:.1%}. The 5,000 margin simulations illustrate uncertainty using recent volatility. Scores and ranges are illustrative.</p>'
 out+='<details><summary>Why this forecast?</summary><p>Contributions to home log-odds. Positive favors the home team. Correlated factors can offset each other.</p>'+table(['Factor','Contribution'],[[e(k),f'{v:+.3f}'] for k,v in sorted(terms.items(),key=lambda kv:-abs(kv[1]))])+'</details>'
 impacts=[];maybe=[];valid=True;roster=''
 for t in (h,o):
  report=data.get(t,{})
  players,delta,minutes=rotation(games[t],report)
  _,alt,altmin=rotation(games[t],report,True)
  impacts.append(delta);maybe.append(alt)
  if min(minutes,altmin)<239:valid=False
  roster+='<h3>'+e(t)+'</h3><p>'+(', '.join(e(n)+' · '+e(s) for n,s in report.items()) or 'No injury entries received. Availability unconfirmed.')+'</p>'
  if minutes<239:roster+='<p>Incomplete rotation · insufficient recent minutes.</p>'
  starters=sorted(players,key=lambda r:(-r[2],-r[1]))[:5]
  roster+='<p>Projected starters · '+', '.join(e(r[0]) for r in starters)+'</p>'
  roster+=table(['Player','MIN','Start %','PTS','REB','AST','3PM','STL','BLK','Poss. used'],[[e(n),f'{m:.1f}',f'{s:.0%}']+[f'{v:.1f}' for v in rest] for n,m,s,*rest in players])
 def scenario(ds):return st.NormalDist().cdf(z+(ds[0]-ds[1])/sigma)
 if data and valid and h in data and o in data:
  out+=f'<p>Experimental home scenarios · listed out/doubtful removed {scenario(impacts):.1%} · also excluding day-to-day/questionable {scenario(maybe):.1%}. Uses changes in minutes and heavily discounted plus/minus. Excluded from the V2 backtest.</p>'
 else:out+='<p>Availability or minutes incomplete. Injury scenarios withheld.</p>'
 out+='<details><summary>Availability, rotations and player estimates</summary><p>ESPN injuries · '+e(stamp)+'. Recent participants only. Ten-game rates with minutes redistributed for listed absences. Starts estimated from starts per appearance. Trades, restrictions and late scratches can change these estimates.</p>'+roster+'</details>'
 return out

fits80,metrics80,thresholds80=[[[[-4.808070554190328, 0.11505584855275368, -0.028114166388890003, -0.1472624607043008, 0.04403487464959374, 0.1467633956842321, 0.21475200944650502, 0.8117405043708399, 0.14910972486369645, 0.05200278647208001, -0.22406440514593792], [[-3.8108048858726256, 0.04377755713203504, -0.007468944426410001, -0.04011388659627162, 0.013791287600843813, 0.0555286408512724, 0.03184186282905276, 0.1885729095396667, 0.044180353284150965, 0.012652657786421407, -0.06537037025075787, 0.1097939971399363, 0.15545924255872942], [-4.616477469495633, 0.05747865288821737, -0.00491834775170509, -0.04902133869750114, 0.01051213270159427, 0.08954174599331033, 0.0311506839496067, 0.21637599503316512, 0.03519657465873037, 0.013976299830760786, -0.09389280371881481, -0.7051504245545758, 0.3195507594815733], [-6.205685905030734, 0.05678468271078049, -0.002976281717066684, -0.0400299819000434, 0.0022413902230427993, 0.07421928184983506, 0.04867818453379877, 0.23118588641026347, 0.04164061316314102, 0.017746026034845954, -0.09984137973569777, -1.6730687600491565, 0.3686985101939473], [-8.186781864936957, 0.050785716354674, -0.002353868942976373, -0.04349357577804624, 0.008925943536965915, 0.05883145288182689, 0.017858176423138108, 0.23451354382005782, 0.042371200188144616, 0.025020920915347827, -0.05872092706165627, -2.061263866371278, 0.3701438096724279], [-9.668465115261881, 0.014079162687886042, 0.0014933322993868417, -0.027636916872897106, 0.022218215975842504, 0.05581077942229167, 0.03567768296305645, 0.22231620997274504, 0.025374659261436557, 0.026054799724852796, -0.024647125000625065, -2.5810059233017273, 0.32714589660562754], [-12.430604130491528, -0.029712727188083963, 0.005343697891913448, 0.030107768650768585, 0.01470447063928629, 0.014621513455113054, 0.03901893983948414, 0.15869365156182236, 0.04202038864090895, 0.0325497399566394, 0.034278897839316036, -3.4539571771756297, 0.2312159172752695], [-14.352309719071739, -0.024496931729627813, 0.015782848190385036, 0.02653961218656259, 0.02584998847057765, 0.08337919879926674, 0.03364250905059418, 0.1441482962209167, 0.0381945994159346, 0.03974393323772771, 0.029855593819689056, -3.9027802290032647, 0.2596038089093155]]], [[], [[-0.6052479190903937, 0.003818831929585407, -0.005194796051632678, -0.00920035518560675, 0.014092490710434162, 0.059663096078972966, -0.3296854532171535, 0.30621950233309453, 0.15360209215169085, 0.04949831929337373, 0.3800665460247086, -1.0628980621051454, 0.7691027444812317], [-1.0459409072266683, 0.0036095049868451676, -0.0015074606676553943, -0.0050910564859605045, 0.015248315456356349, 0.046675442655345, 0.07685988167133519, 0.567389683169801, 0.12447298003107814, 0.06826296382673797, 0.05190647955614245, -3.449915623078698, 0.9560322926371961], [-2.6703523870691956, 0.009337928119436038, 0.0014581235724696652, -0.013472415723206293, 0.016490255741128692, 0.05911487621791349, 0.42705253295128076, 0.923744579647724, 0.10288687087305895, 0.07502121026737789, -0.25400869622163874, -4.274959743696935, 0.7270252116578987], [-4.450855802410388, -4.0970913307469145e-05, 0.0058884974152430365, -0.005119914500081991, 0.015048679480359107, 0.09282893952990888, 0.5204995657641844, 0.8728458627008508, 0.0924405282820734, 0.09545886425030801, -0.23503533454755288, -4.018846576203766, 0.5145481140859732], [-5.943889374005443, -0.0075040774733253395, 0.009185265639280729, 0.0024060880524685822, 0.01574306617975657, 0.09250910506825191, 0.5057405724226575, 0.886730851705572, 0.09631054362621673, 0.1022977359724753, -0.08648828187821594, -5.622854908176644, 0.4287086762968642]]], [[-1.4078552875025698, -0.013557994135069562, -0.003703590857004156, -0.03073445950230664, 0.04163148398335739, 0.06029347997912344, 0.1458997777931387, 0.5527037213738896, 0.1417592189060217, 0.04165210967762346, 0.09970124312223266], [[-3.2232520287681914, 0.0006595908140753951, -0.004996729906527789, -0.01548167058974394, 0.027109842106522702, 0.016923706376495602, 0.03075823801316443, 0.2865557471874225, 0.09022598252889905, 0.02734381664190806, 0.0750329247321793, -0.0965630082672865, 0.18870283947872465], [-3.7892929552935826, -0.005300763240506252, -0.0012632828128660816, -0.028240900196616174, 0.03250697373649434, 0.030946407805573048, 0.05154269346395457, 0.33788811180798356, 0.07743196349144461, 0.029586774728708118, 0.047850699911431795, -1.2309003001705416, 0.36370702492269186], [-4.717260349350051, -0.016994037981012868, 0.0027014951193299213, -0.03087207371566965, 0.03703110949523847, 0.06620054612557079, 0.07197617065254083, 0.38768264672953623, 0.06870154274867651, 0.03084359324916432, 0.06878325615654145, -2.443955454844271, 0.44356446095494917], [-5.732816010094745, -0.02368898421629604, 0.009336826702827167, -0.031965577227347663, 0.03719264523636803, 0.05795327330958378, 0.09653953131903321, 0.38303193491183035, 0.08385449196461732, 0.03360375587133279, 0.0724956275752717, -3.394792701584716, 0.5118251502688417], [-7.367427377825169, -0.034687190745910715, 0.012761824813512707, -0.03485183289561467, 0.036395196507131494, 0.12658780996068794, 0.13852485351771124, 0.39068255079029424, 0.09788044690908425, 0.04276366100879407, 0.06487166528046878, -4.00138510452426, 0.4355322979514435]]], [[-0.9161603092810329, 0.010285524345556627, -0.00730346728462168, -0.022687308143622367, 0.0187125491014351, 0.06598924634097023, 0.22157478266663558, 0.6037693148477046, 0.1857876699737029, 0.04280728729300649, -0.058793332998549226], [[-2.9811930245154623, 0.019285517517975317, -0.007648653983519424, -0.018472339146751945, 0.02280696451150843, 0.03233175102395325, -0.0027620151320158102, 0.4926178245653547, 0.12832134694208253, 0.03680733019683329, 0.09740091733161747, 0.6659384320190745, 0.04745713442348622], [-3.753276065876413, 0.027346461950173203, -0.0042623871616665485, -0.03775587125970366, 0.026156400482108585, 0.08258076146942274, 0.02026144540610995, 0.5432055039563962, 0.15908041468590178, 0.05661399787147634, -0.03611950824673966, -1.5747243437256433, 0.4809671943798066], [-4.671829424687882, 0.024484493800926883, -0.00020027273400520187, -0.03440869411728136, 0.022167293957063502, 0.09349338192099428, 0.3237214913546063, 0.6215854878018717, 0.16909845514029903, 0.057741229269655706, -0.29632171091219106, -4.0002432126568115, 0.6427610661818993], [-5.759348780599543, 0.02032641449876392, 0.0035028186607936745, -0.052311851004688235, 0.027063034450106067, 0.15351360927021115, 0.32556668465878125, 0.7108585805381145, 0.15190527819141406, 0.04323307704134856, -0.2624714932734882, -5.081633263276421, 0.5405427643807934], [-8.207519238451322, -0.0011321232329363673, 0.0032717908564685004, -0.04622329925787208, 0.036949819310760065, 0.09575168858703295, 0.2565742041663382, 0.6481004305229838, 0.14123574181048246, 0.06505901983575306, -0.11379585337120761, -4.3810975573853135, 0.28296195632912813]]], [[], [[-1.6183146015879681, 0.000950340707534609, 0.0019918042326590255, -0.005663474554918049, 0.014408895839644218, 0.02287212213725868, -0.4481276825045037, 0.7849730362336461, 0.1386361520852317, 0.11031856397576613, 0.6861429928839202, -0.6653335284025748, 0.40119209289821917], [-2.7919698614487753, -0.004194825452108648, 0.011569872433873717, -0.010593383103238818, 0.020057732669409682, 0.05588588396632903, -0.010614690434841126, 1.250904636316866, 0.2142618244550903, 0.15213172413679069, 0.34652361774118634, -3.5160993325961285, 0.59425807754812], [-4.739413708818845, 0.000470223940028188, 0.020175057856101457, -0.027389176829386717, 0.025189042171932477, 0.08413286490779577, 0.2504028981446075, 1.9712545232102874, 0.21745235622077028, 0.20458073852609973, 0.12682499467361033, -7.5155727867886855, 0.5798879762581234]]], [[-0.18707707150806197, -0.0012020322321373556, -0.001116556292796275, 0.0017074528989151063, 0.010455720468880362, 0.0006898888403937084, 0.07303893538607398, 0.34090626489259734, 0.023696347012296868, 0.03604708182889702, 0.13288301434469874], [[-1.868698663133135, 0.006292395132126931, -0.0020529265912831588, 0.003175363540740995, 0.02332955767907419, -5.6194478011724856e-06, -0.02847351967584676, 0.5956126620657184, 0.03823876059518255, 0.074127968685558, 0.1423329667782864, -0.08221082009749486, 0.13097603605497735], [-3.2682668046328445, 0.0003936777680704418, 0.002244389463078432, -0.002697667040919823, 0.02996728627233576, 0.017790597265373166, 0.16035401706580213, 0.8144355589250365, 0.03389561873124549, 0.09307063212058346, 0.11755017967692034, -1.2566399532973367, 0.25515641014444823], [-4.942350128053638, -0.00045789922980674894, 0.005327644955139688, -0.010961294007695762, 0.03467042522216603, 0.012395752842038026, 0.08774246682898185, 1.1017692232839176, 0.0797191600014789, 0.10351885307531583, 0.3047815872704822, -2.6537680769599494, 0.23082662773674434]]], [[-9.06199822517322, 0.22232674481453418, -0.03868115303828057, -0.29159257241646597, 0.05483701248475094, 0.27622055740745044, 0.16387383608256986, 0.8383839616912385, 0.20788334596216623, 0.05975664863232429, -0.2317488857776946], [[-4.928253560653602, 0.05029732959691073, -0.010370053464457475, -0.05552061050671041, 0.012725118326600773, 0.07126792773313449, 0.016890920447640897, 0.15233449274395838, 0.045287079545996735, 0.012041784534250059, -0.03252499316537346, 0.035460590951976574, 0.10147797732795702], [-5.614177480013723, 0.06574204875597181, -0.006753635593634489, -0.07189021056474935, 0.010424947857557217, 0.1055213746093937, 0.0015174049255201661, 0.16782377629098869, 0.04070241659022658, 0.012808095067632329, -0.042497585306280866, -0.19866670216197246, 0.1962803384599127], [-6.681373924949716, 0.07661373232060985, -0.00387748336217011, -0.08278290890412558, 0.006583277845177109, 0.11046657058654405, 0.025204254828693134, 0.19510871666419247, 0.04060687749931606, 0.013655471288521409, -0.07995305862962146, -0.6424583402048569, 0.21529838235553353], [-8.39665044697907, 0.07362064309344314, -0.0012026145052079508, -0.07834503887201927, 0.009245291601836816, 0.09674323152825953, -0.00026273172980116144, 0.19326260491939942, 0.04495865713384106, 0.017933847860668362, -0.053322967536625916, -1.0691392406520486, 0.2663641041990304], [-9.172820956973741, 0.04545098390882572, 0.00022336916690382115, -0.05022025048199363, 0.00542746507450391, 0.07039455044324723, 0.0062127515598007195, 0.17729053660858435, 0.04503072944298325, 0.017598681317573327, -0.031143932366359216, -1.841278608882184, 0.3341509644290929], [-10.004189026348389, 0.030601451556380145, 0.003026500706638996, -0.05396323466570324, 0.017055194517147834, 0.09243952810428614, 0.01261661202075029, 0.18193156537513955, 0.03767976017152354, 0.015840168711624553, -0.02139573951580977, -2.309410240242572, 0.3199379243138949], [-12.020897157841796, -0.020934888282103534, 0.0031052170602671224, -0.01862267664891504, 0.029093036698532193, 0.05236499438843911, 0.034172551844951354, 0.1511917907030407, 0.03543026636355992, 0.0180834803534284, 0.005743187891576444, -2.3128287247609842, 0.2009663975051875], [-12.013759391283564, -0.029459162306592748, 0.00821583823738744, 0.013186260152183986, 0.003381794590840406, 0.09850392600551454, 0.025420764044894326, 0.12043859324518291, 0.04138631802622267, 0.016130167280522134, 0.021378391467928474, -2.237124087306043, 0.2617342309710833]]], [[], [[-2.042896051445383, 0.021160551887105774, 0.014015759558807647, -0.01713383107833201, 0.030776384108228996, 0.04467240460446189, 0.511775020130276, 4.38681689863851, 0.2682583691379211, 0.2832941701899428, -1.1955961065306773, -3.7322892701381662, 0.9249411596833597]]], [[], [[]]]], [[4.866640176060643, 4.61197884826996, 0.07057108186470577, 0.06825284408033538], [0.9178261401149285, 0.9178261401149285, 0.11874567917838366, 0.11511574250062044], [1.9953508986428659, 1.8929820271426825, 0.10083439968211272, 0.09742211186043974], [1.3887669641765497, 1.359588580511065, 0.0878492651913437, 0.08470506808333775], [0.5133543220442597, 0.5133543220442597, 0.10034004564535191, 0.09718460050291479], [0.7327698985206015, 0.7264243795084974, 0.15064021885316053, 0.14402413293159297], [6.538932021029466, 6.004413742511309, 0.07873531299669886, 0.07597253036987572], [0.10163222887883604, 0.10163222887883604, 0.056221393202102954, 0.05531037701529332], [0.0077057097444675395, 0.0077057097444675395, 0.004522080938990097, 0.004522080938990097]], [[0, 10, 0.16453155336838243, 0.15835004046746912, 0.49730947434821754, 0.49379508497371316], [0, 15, 0.13596005012837756, 0.13160033534647517, 0.3008063827471456, 0.29786648734564125], [0, 20, 0.09244769531727595, 0.08964689514856904, 0.1683318807374491, 0.16276439662550435], [0, 25, 0.05480157720992786, 0.05307348329225868, 0.08664840208523107, 0.08103068834820883], [0, 30, 0.028751185964054286, 0.02793598117861532, 0.041268618301237035, 0.036587602396380974], [0, 35, 0.012541777723438074, 0.0123122481076812, 0.015908122709211797, 0.013968700330113706], [0, 40, 0.004963733341484289, 0.004850925021279118, 0.006149794422121405, 0.005196234258466805], [1, 1, 0.17724427191588213, 0.1717655675054163, 0.587675295283144, 0.5834454089742023], [1, 2, 0.17746856889595305, 0.17187507476462616, 0.3464971189806121, 0.34292089497493583], [1, 3, 0.1264982882993031, 0.12253130397400847, 0.18555454219471337, 0.18272404939479153], [1, 4, 0.0748419855728084, 0.07267284312388578, 0.09429866535231665, 0.09154542120063577], [1, 5, 0.03767528120797164, 0.0367339231351656, 0.0447008595707943, 0.04105025064188776], [2, 4, 0.1843508375106981, 0.17737724348533468, 0.49910105773298097, 0.49620980559970657], [2, 6, 0.14604168602518647, 0.14181613070296734, 0.28167497531668956, 0.2827362758283409], [2, 8, 0.09231134613033379, 0.08925935886822627, 0.14797651629309974, 0.1479704120308106], [2, 10, 0.05341455862574887, 0.05134522918315066, 0.07584860210457685, 0.07525369849614867], [2, 12, 0.028053570118596407, 0.027312597062519768, 0.03595544522939094, 0.035976280718914296], [3, 2, 0.17760241777723437, 0.1699428401573383, 0.5645489334761681, 0.563760850959775], [3, 4, 0.1291393843990708, 0.12447320240273854, 0.2796235395837843, 0.27081550311774055], [3, 6, 0.07386451583323143, 0.07183460531295875, 0.1330638541025424, 0.12357867709988996], [3, 8, 0.03960875412642132, 0.03867344284780153, 0.05917413696774834, 0.05394913803643477], [3, 10, 0.019031253820760485, 0.018601249695851668, 0.025572862589528535, 0.022802298569507273], [4, 1, 0.19396152035701186, 0.18805037608655592, 0.31763353332025845, 0.3188653869666218], [4, 2, 0.0796867526592493, 0.07699972466939822, 0.09608821197290233, 0.0978420344785426], [4, 3, 0.027371863919794594, 0.02650370075279023, 0.029291256405653884, 0.030199290866854137], [5, 1, 0.2366351785059298, 0.22627501785492757, 0.5002547533491764, 0.5], [5, 2, 0.15430353649590414, 0.1474907485140799, 0.1976493848458011, 0.19812935566695195], [5, 3, 0.060981941557647634, 0.0583066324257714, 0.0652021756081051, 0.06501406039858174], [6, 15, 0.15538165423645922, 0.14889459129752952, 0.5539049146464535, 0.5482332803521213], [6, 20, 0.14466375779435137, 0.13935233354170587, 0.4003115138736129, 0.3937522924562905], [6, 25, 0.11832629905856462, 0.11432722463274776, 0.2707544639106346, 0.2612788849492603], [6, 30, 0.08730444125198679, 0.08405175486512788, 0.17410654992543137, 0.16233647145127766], [6, 35, 0.0583582528426458, 0.056870061293306094, 0.10425058271718517, 0.09496882259444919], [6, 40, 0.036136902433060274, 0.03529531175674257, 0.057122571428116484, 0.052634796429881406], [6, 45, 0.019778527326078984, 0.019349992180386865, 0.02958353966873772, 0.02543098178261401], [6, 50, 0.009932669030443821, 0.009638973391459202, 0.01389564666180043, 0.011676244039613645], [7, 1, 0.056221393202102954, 0.05531037701529332, 0.07569387886862221, 0.07601785059298202], [8, 1, 0.004522080938990097, 0.004522080938990097, 0.004608142804743856, 0.005043403839100134]]]
def vector80(p):
 pts,reb,ast,three,stl,blk=[p[k] for k in (4,5,6,11,12,13)]
 count=sum(x>=10 for x in (pts,reb,ast,stl,blk))
 return [pts,three,reb,ast,blk,stl,pts+reb+ast,int(count>=2),int(count>=3)]
def adjust80(markets,m,rows,opp,home):
 if len(rows)<5:return
 vals=list(map(vector80,rows));minutes=[p[2] for p in rows]
 def dot(w,x):return w[0]+sum(a*b for a,b in zip(w[1:],x))
 for k,(w,ws) in enumerate(fits80):
  v=[r[k] for r in vals]
  x=[m,len(v),mean(minutes),mean(minutes[-5:]),float(home),markets[k][0],mean(v),mean(v[-5:]),opp[k],mean(v)*m/max(1,mean(minutes))]
  if w and k<7:markets[k][0]=round(max(0,dot(w,x)),1)
  rates=[];labels=[]
  for text,coef in zip(markets[k][1],ws):
   label,pc=text.split();labels.append(label)
   h=int(pc[:-1])/100
   sm=(h*len(v)+.5)/(len(v)+1)
   rates.append(sigmoid(dot(coef,x+[h,math.log(sm/(1-sm))])) if coef else h)
  markets[k][1]=[label+' '+format(p,'.1%') for label,p in zip(labels,sorted(rates,reverse=True))]
def prop_report80():
 labels=['Points','Threes','Rebounds','Assists','Blocks','Steals','PRA','Double-double','Triple-double']
 out='<details><summary>Player backtest · 32,716 appearances across 1,647 games</summary><p>Fixed historical evaluation through Dec 28, 2026. Trained on 72,458 player appearances through June 2024. Selected models on 24,354 appearances the following season. Tested from July 2025. Earlier game logs and archived pregame statuses only. The latest available injury report may be closer to tipoff than your live forecast.</p><p>Players must have at least five recent appearances and both teams five prior games. 5,208 forecasts with no minutes and 2,870 appearances without eligible projections were excluded. Error is mean absolute error in the stat. Brier is average squared probability error across thresholds. Lower is better for both.</p>'
 out+=table(['Stat','Old error','New error','Old Brier','New Brier'],[[labels[k]]+[f'{v:.4f}' if j>=2 else (f'{v:.2f}' if k<7 else '—') for j,v in enumerate(row)] for k,row in enumerate(metrics80)])
 out+='<details><summary>All 38 targets · forecast versus observed</summary>'+table(['Target','Old Brier','New Brier','Mean estimate','Observed'],[[labels[k]+(' '+str(t)+'+' if k<7 else ''),f'{a:.4f}',f'{b:.4f}',f'{p:.1%}',f'{y:.1%}'] for k,t,a,b,p,y in thresholds80])+'</details></details>'
 return out

minutes84,models84,metrics84=[[-0.9202659030822247, 0.07947479377709185, -0.005872486259107732, 0.4358060390920837, 0.32574295862339314, -0.10551438829902585, 0.11940775990430563, 0.12078430933479439, -0.024958971723436835, -0.0893462537053261, -1.1843939743497744, 0.11479487653559382, 1.9214530137448695, -0.1401352212865485, 0.03866692382679196, 0.20562971859209772, -0.0076578137116857115, 0.06907335997601279], [[[-5.506005125164064, 0.02180374648314333, -0.005551645888468982, -0.017635227122125362, -0.008504982011904456, 0.17051353309227218, 0.024607925224537794, 0.051147507509027704, -0.02871793103275038, -0.03379046113106727, -0.21563259133223064, 0.2365000992386562, 0.6571189454266477, -0.05781553532439145, -0.010461468056123146, 0.1191432472860403, -0.0010578480970391954, 0.2894963974832092, 0.5199382648574609, -0.055888998203532596, 0.03152740750146482, 0.03267942978465235, 0.0829963149369186, -0.042835639983195235, -0.04438913305528103, 9.728294649267523e-05, 0.04971865023717507, 0.0031855346793052], [[-4.638778779989697, 0.0081228268362178, -0.0029692225663525626, -0.011021861295082787, 0.01674251897381985, 0.06366562489951, 0.011639419954481305, 0.013622956677309325, -0.00797692403722234, -0.013101805897125516, -0.08088855273055262, 0.022144984328009133, 0.19340676835583515, -0.019282865751161168, -0.0020476862132512933, 0.05126399780787016, -0.001086677694197258, 0.06857718597173129, 0.23997387356416222, -0.008221858850340366, -0.0025075960582693286, 0.011230166228151612, 0.020473850880707398, -0.04779485145020244, -0.012706380145401167, 0.007691074172560483, 0.012266064743610439, -0.0035010786599488854, -0.4757049103593976, 0.19340148388521541], [-6.155143763112358, 0.013640301117573658, -0.00026547438588015083, -0.009717507191866046, -0.00016615493731069651, 0.09806063029644618, 0.00672343842914057, 0.015055670553071767, -0.005212678462494735, -0.0048532659403013306, -0.2216948858760183, 0.22039374307807874, 0.12482499074054457, 0.0061568127887030874, -0.005743148492821504, 0.06328017753878998, -0.0010875782450144452, 0.08966100752006258, 0.2733341076420956, -0.02035909700099464, -0.0174550217701741, 0.00987473483031525, 0.008320388487707612, -0.0023354004393343563, -0.008083340730913198, -0.0014733756637651987, 0.013788092538687072, -0.0033711103376848407, -0.969617026939316, 0.27283036893030993], [-8.638780637583059, 0.010044133482006517, 0.0018848858905307433, -0.005502045391850871, 0.006341980192871891, 0.08084186696649395, -0.0017504960222307498, 0.023326814092675275, -0.0012241382948699857, -0.01908054437301535, -0.17790213912725197, 0.06141295686664358, 0.3073939389752027, -0.008648047661698187, -0.005027972534897389, 0.07013917645723468, -0.0012860071358935458, 0.08588584118954858, 0.28370313676424375, -0.013807381181939728, -0.0022594230124696442, 0.008973686636452713, 0.015988467985774805, 0.05332078054024774, 0.003203138039664833, -0.00984372468435257, 0.018416266475918888, -0.0034248781440767494, -0.960294862749149, 0.18984291695487704], [-11.057084333066566, 0.0028433341899122165, 0.002688840476884586, -0.0060614534743555284, 0.007272156088912925, 0.06410037978410402, -0.004242841754292962, 0.020222497012860857, 0.0004603079774981148, -0.012130612239092963, -0.11454437066607089, 0.07161548349080535, 0.26471392698093, 0.008700428360726053, -0.010967260667377845, 0.08532230518954606, -0.0012996471620959813, 0.09398631903199027, 0.2738629005421881, -0.019480151483908248, 0.009695926327022571, 0.008448152214503936, 0.018019990819504, 0.08836597059901677, 0.006571954654301507, -0.01755661656459366, 0.02589003033770004, -0.002758399561281889, -0.8790642113915864, 0.1417420903951157], [-12.072146663194097, -0.01695547665031031, 0.004125808561122106, 0.004551839752636315, 0.00208576376009205, 0.057723227423448105, -0.0008052293844551111, 0.012142129095491274, -0.005518189003752234, -0.0014055990137361888, -0.009644944172426572, 0.17403071591226832, 0.22818550666568377, 0.02207436789014243, -0.012777186174581132, 0.07990430931522519, -0.0009927727308405554, 0.09478352886987255, 0.22211214193795714, -0.034594051369570465, 0.03810867331920565, 0.006842939980735315, 0.03358809665468115, 0.0983954756828533, 0.003800377579337142, -0.013262629899129881, 0.026557699992581965, -0.0016973300594748974, -1.2564645073093492, 0.12726582898368338], [], []]], [[-0.5821113535562374, -0.009344677581659338, -0.0015151099333891448, 0.005606685570945279, -0.0017530505275754223, 0.0378025003402787, 0.0035858202546267953, 0.007259969152549849, -0.0038400589974234857, 0.000792547636686961, -0.10218034937899188, 0.06790943908823131, 0.0828161486464285, 0.0012201001683329574, 0.0009041750974680981, 0.010805623200016278, -0.0002105218443147296, 0.00626808002668715, 0.54877627525086, 0.0394734290000612, 0.25001030486571424, 0.03765137848536843, 0.07230663477848812, 0.010973998783933153, -0.025089575173878026, 0.008979444700152172, 0.039523018684697216, -0.0285260240292998], [[-1.3122238968020747, -0.010858771922174836, -0.00426070071879046, 0.012154401162920239, 0.0044493121273088045, 0.06209340537802691, 0.008375910193415914, 0.013153041619120802, -0.009855253314956264, 0.005813823777465649, -0.2437191763078504, 0.15039388626534742, 0.07061006674820385, 0.0022245649843561695, 0.0027991652844997685, 0.024591850698388543, -0.0007913226693394835, -0.0008865485966971941, 0.2867508173452564, 0.045095611728584166, 0.09335323292524969, 0.052915021965202244, 0.047764015432901825, 0.9055440297048323, -0.20556602036601967, -0.06566623520216885, 0.04787659044533723, -0.08507591254682965, -1.4265575944720794, 0.770533917141177], [-2.521426352320361, -0.0056888416400624, -0.00024615551453673675, 0.0026984250938640254, 0.003679115781328737, 0.0476845703150185, 0.008703446879029159, 0.014468062955896348, -0.008234830015322797, 0.0045253383836626505, -0.13557366725100625, 0.09608919524066138, 0.07392940982578167, 0.017023168357782687, 0.0031085161215178864, 0.028120850385678863, -0.0008872997725744618, 0.0035884233847339317, 1.4401728802672775, 0.06126199139501244, 0.13737592060846335, 0.045265235198931233, 0.06252145614309564, 0.05500107844043307, 0.012000681864322885, -0.004446112364917209, 0.06502999820038458, -0.20778902855497303, -3.0217262470817023, 0.714244369344496], [-4.507149163419351, -0.001096922618155062, 0.002837190541981457, -0.0032628235772918634, 0.006894391091124886, 0.060188585462919886, 0.008513054736090564, 0.010747947229232831, -0.0023302118779620577, -0.005077389497375274, -0.24794661862441542, 0.15740435028390104, 0.12985038792687195, -0.004162435579855382, -0.0012207791014667907, 0.03648939764165002, -0.0008041892410543105, 0.00778294772048238, 1.5826027266713603, 0.06157707156896244, 0.1400598690166618, 0.03481385846988146, 0.05002815840617272, 0.21646625850963358, 0.0929646195842366, -0.029919061944795235, 0.07116608029275699, -0.1784989398056084, -2.4566573933372546, 0.40853087874150423], [-6.5828002128048695, -0.010681201486690134, 0.005967135698200091, -6.29862062267091e-05, 0.002426946139902451, 0.09319052864735305, 0.0033305204979826686, 0.01825691997666009, -0.0007992523943480195, -0.0034201668391451575, -0.13173765392152906, 0.015666227998260798, 0.22168619493245464, 0.00682607900923855, 0.0002344454727196129, 0.03721176239935725, -0.0008642336899096242, 0.008280180415864714, 1.5863940123464013, 0.045985103168897444, 0.23207021346905332, 0.03391555170541356, 0.06799037008161316, 0.3085811200942803, 0.09932740292839523, -0.039091700911722524, 0.09055152020414677, -0.18740413811921805, -1.411172816924542, 0.19151011516199087], [-8.122047999029935, -0.027189606656720246, 0.00934393568875402, 0.01062751655425661, 0.0037363684881511665, 0.09563011286045851, -0.0010259546902208147, 0.01305000364078524, 0.007339406847704157, -0.0034819437034258457, -0.12465192441175749, -0.03923104073514747, 0.3873635340144923, -0.009354854730283439, 0.004041265654092038, 0.04496787296160662, -0.0012936009187949952, 0.02135481207465815, 1.2667571540894982, 0.01783073290450295, 0.4754848956264925, 0.04942254787699211, 0.09637900519414513, 0.6288498268260623, 0.12143079978570318, -0.06573730975509884, 0.09828472485735043, -0.12483897888112322, -3.8070612232339855, 0.19418332082311457]]], [[-1.7566410273518054, -0.02749703579947311, 0.0012771229090303778, -0.01851312700335275, 0.033024968276208, 0.0645299535673709, 0.012376501812025455, 0.019720543596165686, -0.01070787991402241, -0.009693941378488407, -0.01586583108875654, 0.013315614938224151, 0.3103300639763813, -0.014884967924272045, 0.0070522420384628625, 0.039850749261490015, -0.0014184281038708052, 0.008369067261958579, 0.4566661074315211, 0.06370382382825317, 0.20116989472927974, 0.027230137378029786, 0.15688396573467686, -0.12206738377299747, -0.04162146179640173, 0.018048648956905285, 0.04100142865192303, 0.003995850221697696], [[-4.046420905377717, -0.006028471294246741, -0.0006449842140237727, -0.0159010633545678, 0.026677345093709393, 0.020644422755295048, 0.01275955636559559, 0.014725691684897053, -0.010702700804394193, -0.006530486455628242, -0.01903916857212817, -0.040224967669384507, 0.18865621652806377, -0.006011418858854726, 0.004497810546328685, 0.03592643103972237, -0.0012359784212663484, 0.006677977445029446, 0.5799073365273164, 0.04346794872578176, 0.06847451035488626, 0.016732883448878206, 0.09768817766324003, -0.06500665381936997, -0.0022695506721795867, 0.005698305504088737, 0.027177909252278257, -0.023573079713821683, -0.8083072285997638, 0.21482381420714391], [-5.338779515754002, -0.006653236270650496, 0.001642240569077876, -0.045035174719892164, 0.026569128056918054, 0.0343646595082082, 0.01074977950748746, 0.012150265706045823, -0.0035545032252859428, -0.0037558936123235215, 0.026146423289669058, 0.010622087976293191, 0.23699719735495034, -0.009898718984490618, 0.005055866776125971, 0.038110608847961455, -0.001343184650853155, 0.012619428237299966, 0.7214719180937954, 0.023729768981194787, 0.044624887861728545, 0.015976031285460542, 0.11433327385665891, -0.04301542486797846, -0.016024179184373974, -0.001831966128319898, 0.029679287816894013, -0.025923399343208177, -1.1757582143145318, 0.2258877316928884], [-6.84219469834192, -0.018030449811777496, 0.0030503953225002466, -0.04249057619473725, 0.0271518207307774, 0.06709445132655537, 0.007331694618409305, 0.014962870822302667, -0.0026978004441720444, -0.003500054301121946, -0.02825104440699482, -0.030172491589075864, 0.343281930176479, 0.0026248120118136198, 0.00556107291402008, 0.042826275337710266, -0.0015012043426670878, 0.014021725402647999, 0.7713359914852435, 0.026550833227652088, 0.07807469242005922, 0.010361911668594728, 0.09844318466882958, -0.037655468855848084, -0.02567849502659905, 0.00022535956730600817, 0.030817645041317145, -0.025720760009394463, -1.3464658355479315, 0.2123806378172335], [-7.965998051100721, -0.021935697866708116, 0.007852062896612763, -0.04268146036578743, 0.023820139839157164, 0.05649280954873298, -0.0007202607516343537, 0.013629620954214756, 0.003677499989993732, 0.0012131660991439577, -0.036434010603729056, -0.006836471072795097, 0.4548808605402383, 0.012403263480844251, 0.006588744112614914, 0.04497072827236162, -0.0016208015547132682, 0.011640599372116096, 0.6975549408656999, 0.03217550431499137, 0.09303911977009234, 0.015092006073413973, 0.11796911678361828, -0.0345779006199184, -0.010942266582516541, 0.0049012233640995705, 0.03388095779271769, -0.022965502853018013, -1.7118758835357626, 0.28686281234220823], [-9.670637592585617, -0.027122751881474897, 0.011008099060044076, -0.04035468005914853, 0.02512904418686828, 0.11522541511442637, 0.0005247746665699931, 0.0009891150238068892, 0.00482921280600639, -0.00035708707295919356, -0.24199555221653227, 0.1985882955729915, 0.5437861420877073, 0.020784489908927745, 0.00921791288687778, 0.036737887761838485, -0.0015436624006982737, 0.00911993690077682, 0.6476507651372169, 0.036842563570357874, 0.11525516813164924, 0.017967595372021306, 0.1463654777619591, 0.00022532078173913219, 0.01976612117466474, 0.007673540255512356, 0.042574126445807825, -0.020963007349550037, -1.9662661219580422, 0.22542416797964393]]], [[-0.9489377294764543, -0.009109082885911036, -0.002681146002181899, -0.004846691695486102, -0.0015260522804843874, 0.07145412409617743, 0.010483356327672413, 0.007961154208365179, -0.0057948116654328, -0.0034700351774934494, -0.118127203751918, 0.02568724720810763, 0.18488133878964658, -0.007367919072129928, -0.003134975151463239, 0.02545967018278956, -0.00010694128706854717, 0.02382658212156449, 0.47186595315111457, 0.09800027606693008, 0.1811197577732828, 0.029014008696078168, 0.16451178410980058, -0.05209134906450967, -0.013606559569918984, 0.0021249577902903607, 0.03766194292548274, -6.225374318796762e-05], [[-3.3560576883421582, -0.0016823995778359178, -0.0035859028201793023, -0.0008127722733899127, 0.004764534519172881, 0.03753942986279977, 0.015505094790397444, 0.01356169498786812, -0.005953641608733691, -0.0011062564026920881, -0.12081985401706413, -0.01001504879792244, 0.14202742844164035, -0.0031122859299524065, 0.000414589250163928, 0.030735061714425166, -0.0006804167360606584, 0.0184433742395265, 0.6557801858804058, 0.06606414965460146, 0.14426835439068722, 0.013580591377123183, 0.12153407748734532, 0.015457710951124604, -0.018856122804278463, -0.0060495245577136154, 0.032238365596494414, -0.038589209801226425, 0.07929599320503454, 0.08574052505618183], [-5.243456250248181, 0.006866480692597914, -0.0012150616513657766, -0.03151408252818666, 0.012644110715432774, 0.08921766088426238, 0.010065558094317136, 0.009423774110835068, -0.0017112715641107751, 0.0008011426279672814, -0.16703984583515424, -0.03070525097303854, 0.24533246866224329, 0.0006858040910314347, -0.00350236348726203, 0.049624018565962005, -0.0008974625478961084, 0.024568894667116047, 1.0708376150982801, 0.08994391576933655, 0.02406045667360793, 0.016408505379670056, 0.13499758272187098, 0.016479302763176988, -0.00119180862737556, -0.009267168587488234, 0.051726324214940354, -0.06349510599196508, -1.8372968618281726, 0.33017061634301503], [-6.8163237172758055, 0.01182145455662872, 0.0021808600241900295, -0.02509326484828591, 0.008351960578725254, 0.09925510220887945, 0.010135950097510556, 0.005192902958996817, -0.016471014110372766, 0.002908256699823006, -0.417468049393324, 0.18660962616065568, 0.31725064530982483, 0.0222710286055113, -0.007536793047822125, 0.06032660675225307, -0.000926347609928716, 0.02208765197241481, 1.0966529333855037, 0.08121314801044904, 0.005089733363036312, 0.027915619766154927, 0.14927162076038425, 0.1422154078768517, 0.014036987497792693, -0.020670083440945758, 0.05011806677895821, -0.05585112683990898, -2.2263028315901963, 0.30554164437088177], [-8.2214509615315, 0.002105182121697177, 0.0023690476928327053, -0.034208574476996365, 0.01308986884563598, 0.15529150128926406, 0.015545109145102426, 0.007639430851656701, -0.011699678196091905, -0.005573878880620799, -0.5382209304760764, 0.21660074562262469, 0.4297864671584689, -0.0029743120192857286, -0.004519099526213616, 0.06251532252737672, -0.0011337658531168258, 0.018235497871473463, 1.085947262844743, 0.06486938944955459, 0.04644491052683218, 0.01961488105484419, 0.1659585569150699, 0.0666836592334675, -0.004414434494381741, -0.0028501536785039677, 0.03819846186134135, -0.047387720360313655, -1.988082691617042, 0.17174908824403087], [-10.450307471796688, -0.027810205031184136, 0.003300905104525042, -0.017953141650031756, 0.03140244668455555, 0.10071456691027503, 0.01029040602359618, 0.0023450640111411973, -0.017088757860774552, -0.0034689626858232132, -0.420688212219366, 0.044059264635399206, 0.5770627954492702, -0.0005628033142739733, -0.008005361781567133, 0.07611731071657775, -0.0011410904749021874, 0.024111250733508536, 0.7658989626168327, 0.032968093371107954, 0.16451625167295383, 0.034896512829862544, 0.18742077654763215, 0.3024743174270714, 0.014981868571127776, -0.024668561409421908, 0.06096394885618781, -0.025724792156682514, -1.9225356346237408, 0.014845463463344546]]], [[], [[-2.220106504586407, -0.00233715878583879, 0.0020899831974774898, -0.009386570649147179, 0.023544639686307572, 0.02159131793261917, 0.010448636298923834, 0.003924309499515828, -0.0008049203176048122, -0.014448786274850429, 0.09665915935373007, 0.017989231568806493, 0.0525333469738093, -0.01887178393097352, 0.005577819927961863, 0.008294500887553086, -0.0005759449567012006, -0.0017834366255275028, 1.3741605064258486, 0.11147836462693171, 0.24561350799066778, 0.032009461383457775, -0.0501578312175114, 0.3562924455171916, -0.44850933301220325, -0.00635435951199714, 0.11187596016231412, -0.27415817277599114, -0.7957651922022512, 0.29124629067570734], [-4.133929290933695, -0.009362274404097103, 0.010836915157510094, -0.017524945172433033, 0.010754658710723345, 0.05650708938520883, 0.008296113771739402, 0.007903085291988497, -0.003493771094825034, 0.00318662524662613, 0.20231526865907518, 0.021065203267066127, 0.05921153147742929, -0.00037744271735842794, 0.005220433579010532, 0.014185430185532748, -0.0006587582694992622, 1.778757804351673e-05, 2.365531541873424, 0.1684697376769861, 0.2846580919073228, 0.009346221727219967, 0.11918075862933207, 0.09519791307235925, -0.44956078291662677, -0.03309548646550573, 0.1575999613325496, -0.4184339254436845, -2.184735029874704, 0.3009588896335254], [-6.95509037227424, -0.004473853911735532, 0.011048802653310204, -0.03494622296284145, 0.004577176729506559, 0.08517894216378645, 0.006247866319598377, 0.011214727995860017, 0.0051423048777949985, 0.0015325417190294249, 0.1423621552442635, 0.2539090302744842, 0.020366439790743884, -0.007139646679691154, 0.008267227128116044, 0.005723071921195908, -0.0005868763205596839, -0.0050158458862383645, 2.942381042862155, 0.18461134900565646, 0.23978143025782397, -0.00766044278616255, 0.10454759102107798, 0.5244981463166309, -0.15255761665436177, -0.028337927324325794, 0.21104264321574884, -0.47690584136869735, -2.54544795744384, 0.09499828207436564]]], [[-0.2576834766424181, -0.004599466643586724, -5.843777314994985e-05, 0.005712413765242903, 0.010106623284512723, 0.0015186150194585796, 0.002470766009243723, 0.0038541221098311344, -0.001998660335044727, -0.0027329660613486318, -0.023473531623001066, -0.03447895129613102, 0.06273279450327929, -0.00577014158995076, 0.0009074174658590715, 0.006556015763824697, -0.00019718466071954395, 0.0010889369009665253, 0.2573915883652095, 0.003588338845483847, 0.18998000091943493, 0.00973416717712578, 0.04207349907358035, -0.053775199527565494, -0.11396304599612324, 0.00879368649891219, 0.03674326268434349, 0.04378800711842982], [[-2.303203657345513, -0.0028809111205423273, -0.0007896343528437712, 0.013336844579418524, 0.028074178019119413, 0.0011772320880463782, 0.007718619788166302, 0.00831126455207648, -0.00410992152936331, -0.008090335395288443, -0.06774340084961311, -0.1058912926591989, 0.11919795864544967, -0.014481097381374798, 0.002745687098322195, 0.01837011401515021, -0.0006557202449433073, 0.00014855875401285714, 0.7268944035299439, 0.00020568613905155348, 0.13160703360625448, 0.0063332251712945545, 0.07864693580605839, 0.11596631124856875, -0.008065585129653522, 0.0021888873477345794, 0.07662383078993223, -0.12301253837281238, -0.15705292019091652, 0.12775818389167776], [-4.204194492013235, -0.006911247634337383, 0.0026111016244387687, 0.009020209286536292, 0.04113675009704901, 0.01856305430402974, 0.003341918645778326, 0.012997966018778074, -0.0047107838580999475, -0.014063968675368207, -0.10428019712495125, -0.10560334660637671, 0.14931639750082384, -0.01732968897494223, 0.0021693996630073485, 0.023943263695846415, -0.0007591956738044958, -0.0024736153147829586, 1.2432731195091933, 0.0035233323614284506, 0.24074306605371654, 0.009791116265506048, 0.08416237597397856, 0.06382940348887003, -0.22088726632893566, -0.009132085764552541, 0.09581835352509305, -0.20503381818323188, -0.6147865529334303, 0.13460554281921125], []]], [[-9.477544168931413, 0.05485593051469613, -0.004346222597457283, -0.10749586428464084, 0.02788461581039044, 0.3104070749989081, 0.044329929940797985, 0.07817795243879543, -0.046287144110997644, -0.0426304998196103, -0.280234156392693, 0.2696509083452021, 1.1497523582512787, -0.06709210029757527, -0.006733902556245998, 0.18149921429462454, -0.0023740038341983935, 0.15678892945659315, 0.5826048421744983, 0.04696534738671642, -0.00010924663098612776, 0.03293811841544036, 0.14457619904942667, -0.046523738884060487, -0.02819489188478661, -0.012553022446096634, 0.054498940183331325, 0.0018761194625362776], [[-5.815836035970862, 0.007807491134130939, -0.0025650435938294087, -0.02246873531116677, 0.014236394865481252, 0.08220739336656802, 0.012654824793564667, 0.01803860922283489, -0.010886444336207956, -0.006222078705904298, -0.14187413537280824, 0.10006194304699266, 0.2447986535373672, -0.010543563168910324, 0.000768221096338502, 0.05277904452648873, -0.0012206275346437966, 0.023763974170407248, 0.18136176285181954, 0.01161308910068588, 0.005133864087744442, 0.010002330737594451, 0.036960365458639705, -0.020945142764122918, -0.0005921573077700948, -0.0013062892203988062, 0.011220317051674514, -0.001379083694449739, -0.4319847900510481, 0.11570162087850121], [-6.894476025818741, 0.013488327637148245, -0.0011259026885493551, -0.03444310417292823, 0.012599114326788976, 0.11444897470771555, 0.011040510537439489, 0.014213421788459624, -0.00877946473128031, -0.002307171423069268, -0.12351553892974909, 0.10610746950339145, 0.27428199804857295, 0.001506938887999477, -0.0020815963747643934, 0.06288364258909326, -0.001324808687714445, 0.034085818033436, 0.20417898099328866, 0.00824330166257477, -0.004659125713469718, 0.007855097094836313, 0.025101161099735685, -0.008979056384420751, -0.005907165423634751, -0.002600792842502593, 0.01223820075010923, -0.0014250519481667824, -0.6794341407900014, 0.19181582554988538], [-8.582466189175108, 0.018305848958417352, 0.0015287406364759117, -0.04704548234025477, 0.01522033709233837, 0.11692962298936034, 0.0076370693027001, 0.01865339488585525, -0.00483201868604726, -0.008962670654455683, -0.03993172296880784, 0.003121517457689376, 0.3222601495897664, -0.0010208226258828165, -0.0053618957682013, 0.07348236403346567, -0.0013520618321812433, 0.03667130142827282, 0.2332805342355308, 0.010702333495490745, -0.011284666491758648, 0.004744002782471771, 0.023508144533577028, 0.03256078144584743, -0.0020320437826252505, -0.00850092651522772, 0.01289235468785682, -0.00145725191493967, -0.668938289447552, 0.12872500702321163], [-10.453712366805851, 0.011431859967723298, 0.004059077385960775, -0.03473340428786308, 0.021220456503605052, 0.10475075960167819, 0.0020130388149832176, 0.014467551495165347, -0.0003086264917107799, -0.013143310189198124, -0.1923688218151326, 0.1359993349682637, 0.39020712989806366, 0.0016918078768698524, -0.004468445958439376, 0.07448939555106392, -0.0013599621305080242, 0.04568971734645435, 0.20834428237392724, 0.009339432042804852, -0.006589970253491427, 0.006670580340399009, 0.0260488308571064, 0.0338914493256478, 0.00239706988958296, -0.00941201132250228, 0.017364415128875918, -0.0011563217969622359, -0.835918680897489, 0.1633411409038447], [-11.410355884934653, -0.015156774345707398, 0.00760400762706349, -0.007147906809505448, 0.0011381628894591672, 0.07743632669207409, -0.001376783874874873, 0.019992466320435793, 0.0012879622036114772, -0.008296927743117735, -0.11861797905148516, 0.19460547178794213, 0.36479179307102205, 0.007811188268547045, -0.009249097123265264, 0.08286618789988402, -0.0012717197823868837, 0.05307919446491357, 0.17491757836491867, 0.009992303023016819, 0.02260658767368479, 0.006035850285418751, 0.021166453039713914, 0.0871090643464168, 0.014771807586535853, -0.016216585739579292, 0.016850840876807667, -0.000876223242559051, -1.2309783990005172, 0.18780815657694183], [-11.827184563909384, -0.005421854674114266, 0.008224059236118486, -0.02353784527754685, 0.011969783443733985, 0.10000457339666066, -0.005525504929901089, 0.016625714838211722, -0.006643817611313874, -0.0006767691343329667, -0.025517795809329953, 0.26383750448855703, 0.2934654435719978, 0.030983426555260228, -0.011427116242119003, 0.08428171397039289, -0.0011521463542868223, 0.04543364781754879, 0.1614659681841989, 0.0055150371869445965, 0.014401797971372811, 0.005702338202829919, 0.02982280462053718, 0.07010547607563193, 0.007887501042409924, -0.011648486645948721, 0.01479709271130887, -0.00020955347267559812, -1.88623834922656, 0.20070359765688353], [-13.511996242453307, -0.02320319669925535, 0.006966219719172512, -0.007146720175484852, 0.010283347877577119, 0.05583105833567134, 0.0023821647845204508, 0.025058414373743516, -0.011107457607202028, -0.00639781079776401, -0.04393845853204043, 0.21570865775271278, 0.5510471367044659, 0.008024750293159152, -0.008162916194571202, 0.08250369796649171, -0.0013241056670163754, 0.03765153909171681, 0.10530153513149687, 0.005304766292219317, 0.034760623428458565, 0.00047665467783433426, 0.042393095581219495, 0.10628057889256823, 0.0027450147230099154, -0.013668692495659737, 0.017671188922724585, 0.0006202615229099176, -2.599829352635825, 0.1517454702537621], []]], [[], [[-3.7271058306528513, 0.011211545769082194, 0.010780742293599153, -0.026612957031333623, 0.021100994707629682, 0.04619921251080835, 0.0061044672424558424, 0.004295564559515262, -0.013556988610747478, 0.005170666994634407, 0.20557481535782146, -0.0009558730658574911, 0.530427824635563, 0.021838215918866127, -0.0022451144672007966, 0.04294580021762284, -0.0008372740309282543, 0.015403714039521526, 2.1474175955709933, 0.08339800992533904, -0.6865941770869883, 0.07083899659237657, 0.3498069386376742, 2.5821428939558855, -0.1359972408872159, -0.019557965444196985, 0.29238194964723346, 1.6221495351244664, -1.860991253472394, 0.5035192969853998]]], [[], [[-7.485223702378016, 0.0011664131651902968, 0.03110924888400736, 0.03767653204294977, 0.014679975598179634, 0.2509301448452455, 0.0024413917685152426, 0.010535228146653008, -0.015543826089162811, -0.012355578826903657, 0.692687337352263, 0.4723480873315935, 0.2760015593133096, -0.05045887345356846, 0.006559834943747319, 0.023629486011252962, -0.0005352402346848768, 0.05658819665102142, -0.7843756248003851, 0.36701175388665996, -1.6922838943596017, -0.1558611460006611, 1.7965403195807788, 4.816188311410791, 0.0, 0.029051318494298494, -0.7838683495343634, 0.3275267976990296, -0.8082376306367406, 0.6823124118314029]]], [[-6.299638632130687, 0.03897930175489988, -0.004305796739681907, -0.1007069153032515, 0.04171794096585401, 0.23883615527271043, 0.034736394079038516, 0.07007964536724595, -0.038836715971141064, -0.04401262792521319, -0.132879111813868, 0.2543566256983807, 0.9678493476619227, -0.06663315946001884, -0.00313413293434626, 0.15670744656136437, -0.0023189670335188356, 0.13622923378877133, 0.607583855135138, 0.03429542822495843, 0.013003688599648509, 0.0325578251132434, 0.12295376913360852, -0.053542674312099636, -0.028005828460242334, -0.007649092055141596, 0.05944353384136269, 0.0018706903760137992], [[-5.307463756986116, 0.015104483550469732, -0.0020357670481181613, -0.035658378770096595, 0.018290640435391557, 0.08812090000814755, 0.011172703477752408, 0.016875851450284036, -0.008824025549629366, -0.007062332087086875, -0.1508300157453363, 0.172202608681549, 0.18365510871316557, -0.00941221790548415, -0.000596954322636183, 0.05481325811374547, -0.001210321720896052, 0.02782963402544526, 0.240954588132282, 0.010828084049248345, -0.005810067883267363, 0.008531114132262369, 0.01941663485734512, -0.01800671709971064, -0.004981165917154319, -0.0003970192470556203, 0.011711129120749463, -0.0020374999198759713, -0.7403528167332188, 0.17041158287845706], [-6.791863355047862, 0.01663552116763571, 0.000589303152434768, -0.04772065826380311, 0.02072933251314441, 0.08928789986951317, 0.00569583800428988, 0.018536975546217502, -0.006206377386773337, -0.007180426876949094, 0.01183849890567739, 0.028421156243586435, 0.2401626273435728, 0.002324785086935914, -0.0026428184863998803, 0.06202000828504132, -0.0012546490058646421, 0.03515684300676494, 0.24948949180617883, 0.0038079268470818583, -0.010928454642846145, 0.00897097108583661, 0.015541964239979835, 0.00013840788859366653, -0.0037309961863721238, -0.0036996970893167823, 0.01534883269960565, -0.0019968898117446038, -0.6449887766814077, 0.18792109970007068], [-8.60024976480385, 0.010814831698449937, 0.0032870428026337377, -0.04275261729672577, 0.029803980718781653, 0.09420368014538251, 0.00395983528028287, 0.016042280561698256, -0.0021986046837754116, -0.018845602811193764, -0.0932797565999282, 0.06213956993368786, 0.35016065209892683, -0.007500227194484517, -0.003447465870244977, 0.07097613196815579, -0.0013958878585144851, 0.03915120538600329, 0.2561219958803742, 0.0030413160233485792, -0.007403862030374467, 0.006889150581664851, 0.025673152117793956, 0.01864823692343996, 0.0033784343732134363, -0.005711949085839823, 0.01762159369039839, -0.001897400155350409, -0.9707315520364194, 0.16900262578489422], [-10.327847702588983, -0.004513911168334904, 0.007662124147583204, -0.0231460706885436, 0.01704934386357474, 0.06619998953251668, -0.004905225333360722, 0.01777984676442108, -0.004991304412591791, -0.005457415792109802, -0.11635113570251063, 0.2991841426291729, 0.30301032055687843, 0.023881311107741946, -0.005691355302756019, 0.07604447742767995, -0.0013704587307168817, 0.045474415198812464, 0.21828361914881605, 0.003720808544626749, 0.013607009330665353, 0.007219078645698183, 0.02216301161808787, 0.0539348301827076, 0.008744351520807913, -0.014653912837484113, 0.023475705510426655, -0.0015014011669995247, -0.815230934142994, 0.16122371015649808], [-11.67356374075259, -0.024083800749130573, 0.006148262095069524, -0.01817123831647813, 0.00887035889382208, 0.07837989217075012, -0.006114296419044528, 0.022965505389350382, 0.0012431281266036221, 0.0010959383373999399, 0.035796808622095416, 0.21500518837975097, 0.2891824997059681, 0.026299181985900186, -0.008692762947327322, 0.07812220876803747, -0.0012474366146638007, 0.0483337262369487, 0.1905916650361752, -0.0028533397080004208, 0.03093427919345198, 0.003360594786705276, 0.025297680390217573, 0.08661755045770646, 0.005420831874291454, -0.015215548430645823, 0.024893679630612828, -0.0006110086332263418, -1.4459835895302964, 0.14332793558791848], [-13.006530623443734, -0.016956270657953108, 0.007678020204749958, -0.020713663746844663, 0.0008661145808532044, 0.04833463512756289, -0.001234517310987009, 0.02033289338537748, -0.013574206197529439, 0.012643250042663387, 0.1945673788935907, -0.00019360744277238182, 0.4698778844508599, 0.046505699758985344, -0.006742999655884488, 0.0731126808069882, -0.0011710405736807292, 0.049991440785093606, 0.1206721592576168, -0.0021886838813446347, 0.029226905506520833, -3.14097294209327e-05, 0.044605672175073295, 0.1499636868576893, 0.01049357554068078, -0.020978924371175788, 0.026755021206608144, 0.0008441180790368667, -2.1986964360563466, 0.050890502335110846]]], [[-6.722982281699283, 0.018076680400918102, -0.008077451028026318, -0.02725444823048298, -0.004001339417287265, 0.24446638884689018, 0.03226364506926336, 0.0589048288639976, -0.03580489313198023, -0.03211526123152944, -0.3939115609237008, 0.2640691860175083, 0.8406009850193963, -0.05794096313861993, -0.013319966821206774, 0.1431846638691684, -0.0010630761833158532, 0.22267193346539124, 0.5246963588177872, 0.0020419245056912567, 0.04685963853338352, 0.03541471287743774, 0.12280198069103614, -0.026550198473969663, -0.03660935280583104, -0.009808864031301533, 0.060945013455305765, 0.002605820598319048], [[-6.1255333262884175, 0.009757572491507972, -0.0017912830902032599, -0.01927360461441846, 0.014991378412105348, 0.09801944985352658, 0.011956230754958287, 0.011396363446073426, -0.005989869246803735, -0.004471996582184219, -0.1680551810978674, 0.11080087396731778, 0.1985531383738932, -0.004755527587586042, -0.003306838287973864, 0.06151169841047499, -0.0012040773743481545, 0.06067114731407321, 0.21372701230802033, -0.006831769570801087, 0.0009850511301804862, 0.010357764283286048, 0.032676173118804316, -0.004237398332684929, -0.00951813786067391, -0.0026335054427284337, 0.015853957346479895, -0.0019977038101010587, -0.74553605270206, 0.2202677681797158], [-8.130271351898063, 0.01456858868759088, 0.0004418531250380036, -0.01679179884110812, 0.016629586423516307, 0.10952681861232737, 0.0039907044094120514, 0.020153505224627985, -0.006180530860624819, -0.013642804865427311, -0.2127158679333866, 0.04536312884612432, 0.27119741972262307, -0.004752362047299601, -0.0071191131790023735, 0.07638589895687296, -0.0013526355763620807, 0.06419750359994589, 0.25344297133867977, -0.0008054634473665558, -0.004826776204090474, 0.008203978670156528, 0.02303017718127613, 0.03725887862839641, -0.007523081249655164, -0.007375647567456652, 0.017317512248279796, -0.002327871835200787, -0.7432324597399791, 0.17367104225015292], [-9.720170752325759, 0.01152008879220958, 0.002038637839093314, -0.023602337996388417, 0.006303901695280412, 0.08811158100037243, 0.006149120473227614, 0.015107826294376446, 0.0001367432145298825, -0.012770141929307983, -0.22750257881767186, 0.11637047767351509, 0.35666603156341736, -0.00025920215096872736, -0.006950022507327158, 0.08278534765690825, -0.0014077832240121445, 0.05943061659744198, 0.2662665587529412, 0.0077870291350793435, -0.006287100729438249, 0.00528739366603028, 0.024271112067535978, 0.06398054233094248, 0.005537512741620173, -0.010999609274263505, 0.021390489889930985, -0.002489865612332292, -0.8721099917858156, 0.2115300266360128], [-11.663597534936299, -0.011230324437348012, 0.003111295925012932, -0.006455655788939428, 0.014344412123814081, 0.07677712005862045, -0.001195369059607442, 0.013105892250679027, 0.0012390896427815787, -0.011972515933867115, -0.3659273094378345, 0.18230341247867216, 0.4335185774028419, -0.0005846787225803066, -0.014181769115008697, 0.09551190596944951, -0.0012747240539653037, 0.06456696434936894, 0.24230226596499457, -0.0002977888720282058, 0.023233090532047956, 0.007187149560056259, 0.02773419406611162, 0.08653280732153792, 0.011176961759199324, -0.01471491537602248, 0.026349153661358513, -0.0020623285676058785, -1.0519292819909745, 0.17102719472676653], [-12.399287165226209, -0.016157971224773124, 0.006850990654282192, -0.018879011507109925, 0.02214792835846656, 0.10456145816652003, 0.0034403140777625133, 0.013880644804763063, -0.00989921544973281, -0.0047884093699915205, 0.09383324051459027, 0.03169702436139174, 0.31733229629302323, 0.03064809143064284, -0.012882436744974458, 0.08480435127829324, -0.0009906067756465273, 0.045475280520663866, 0.23125968995262625, -0.006350542683465382, 0.025896764623880828, 0.007310440319747857, 0.03245118641475287, 0.09756724362464127, 0.008938189381317123, -0.018002958679712442, 0.0252475214980646, -0.001210588143151536, -1.7239461081697294, 0.19226300598534488], [-14.090780415287107, -0.024386106376842256, 0.00711709775113138, -0.008886393442401386, -0.005125746785735546, 0.08461798163839937, 0.0005776056896696551, 0.029109977754137505, 0.0029408853442668484, -0.0008786083086839698, -0.1422559711938704, 0.12226769935118309, 0.4654580569940261, 0.006353523061488919, -0.01624368896979353, 0.09264380172229533, -0.001093271566049524, 0.044520595927791264, 0.13780277496686594, 0.011252484236490416, 0.03409006978971207, 0.002296185156894603, 0.022204543727920183, 0.13958949371193544, 0.012140297208954175, -0.010754711433412216, 0.029621630087186757, 0.0007903431520185071, -3.07930522299996, 0.1186292927212152]]], [[-2.588204386680691, -0.014028892191854433, -0.0051899329612909995, -0.035909711987714046, 0.02869008932434278, 0.1366863470667245, 0.024933290051407035, 0.02786788203952104, -0.018937672082827074, -0.012564157543796719, -0.11952939455547068, 0.03551489468106033, 0.5005019134601282, -0.020934466439973123, 0.004695147146665589, 0.0633685408118913, -0.0014968279055226788, 0.03104978985504045, 0.4718465404506941, 0.07222960736922557, 0.11820756681457704, 0.01962831195567409, 0.18218969909544105, -0.14574687973091574, -0.04763079992134793, 0.027546026474218034, 0.024479344787351563, 0.003693337924486934], [[-4.276726058874308, -0.0010528878391748663, -0.003057446266212443, -0.02018417044468849, 0.02422470275942666, 0.05355756961659988, 0.018775785068218087, 0.017398890083667594, -0.010665858234957982, -0.011322276515643086, -0.024490698938779164, 0.03311775547450415, 0.16073717017963696, -0.023228320117810262, 0.004394074241938379, 0.03947033705795647, -0.0012153453066506893, 0.020257799382429862, 0.37067259622097515, 0.03987865065693018, 0.055011680718472136, 0.014803151097440993, 0.07765767339552351, -0.09317082618739025, -0.025212455233474, 0.00884096450715292, 0.011967781096495527, -0.007487644041402208, -0.1721295586167845, 0.08896946296663125], [-5.606777679132934, 0.007886938746904701, -0.003741367043887383, -0.04100823233409381, 0.014912810926024301, 0.10005942283406088, 0.014118281215992873, 0.013041019031487248, -0.006953530602597092, -0.004640304872097242, -0.0650523005935146, 0.03316593029018268, 0.27396276760225524, -0.003311694606014287, 0.002034515738878702, 0.047825321496652445, -0.0012723100156380868, 0.02614864458948436, 0.4924795937965609, 0.04122227111580262, 0.004006161299692001, 0.009131970784413562, 0.08511403289278516, -0.05500579763091416, -0.016587436007531004, 0.0029733998210122953, 0.01211121089784002, -0.010542316970052016, -0.8831472006808974, 0.18595751416425235], [-6.720684233531211, 0.002832455491453255, -0.0005750471596429319, -0.049962353299130936, 0.02506564161555375, 0.09078884046082782, 0.00950344772600595, 0.015884602052406223, -0.006527666935205747, -0.008228453041043105, -0.11231907107986706, -0.00788410392721892, 0.3751903065900542, -0.004071153138516293, 0.0016689137253261314, 0.05276003013304215, -0.0013817836092082677, 0.024028733823397493, 0.4840418435709671, 0.024181772035121903, 0.011534761408675496, 0.008841928551413112, 0.09891491187749979, -0.059849129037054416, -0.02113709793921006, 0.0046754125869977875, 0.01626532097335298, -0.010129754646772248, -1.07715561713201, 0.26790665658068535], [-7.920573330762798, -0.002377088294896705, 0.0005059293429036841, -0.04767005321398064, 0.03052279057787158, 0.07773211391712512, 0.003978700264645671, 0.015062595076623414, -0.0050425588701330975, -0.005103517884005506, -0.26832157277951835, 0.06211421917824088, 0.5171426408884497, 0.005497568277772194, 0.0002645656012773706, 0.05600924764612314, -0.0013721427033745069, 0.018664429254991188, 0.4983295741167227, 0.018410621485481622, 0.01592654682683033, 0.010862142359413747, 0.07785587412461872, -0.015470261288963092, -0.015797142033707606, 0.005870502835824983, 0.017797096914925915, -0.0090832058558719, -1.2714300450126332, 0.26210907203361317], [-10.628505869810777, -0.013833030787186925, -0.002415793252820397, -0.03993978197565951, 0.017641148821870047, 0.1456575042229076, 0.003041407230772884, 0.01206209224169289, -0.002072516673569742, 0.0013802774283984813, -0.2715293012977669, 0.015393059521677714, 0.6188361246238689, 0.02033917917557853, 0.0016303875836409432, 0.04973952890284715, -0.0012304807590749927, 0.018544437353646002, 0.48915272181417824, 0.04038534907242994, 0.05021099651554456, 0.005068223925059127, 0.09025356195613388, 0.012442310226150192, -0.002131942409184031, 0.022146717714381342, 0.021760561596733046, -0.008423043146657417, -1.5043773338871467, 0.09944186080721602]]], [[-0.7427542122277901, -0.008698356995662664, -0.0007306524670404849, 0.0012325504083944931, 0.014449530882903, 0.013562793166377304, 0.004922411180743878, 0.0050539121996433815, -0.0025167594840920875, -0.00523875846666139, 0.049646581223664256, -0.01932755569918438, 0.08367132298834368, -0.010285587060594473, 0.0026690360972292646, 0.0075940385118052805, -0.00031558179011122715, -0.0005873424777112848, 0.2692750039480953, 0.03274880604040283, 0.2377639073493835, 0.016221048633564866, 0.03685623377195138, -0.07580007356141244, -0.1629989833626705, 0.016901523730565693, 0.007679588244019984, 0.04966387684567059], [[-2.416273045201496, -0.0036495147264377554, -0.0009814863009759527, 0.004154780043583294, 0.029605653721131792, 0.021704061844555367, 0.011460746441192262, 0.008373915930915701, -0.004490049137216004, -0.011881121446667106, 0.03816683440471123, -0.07093855423382596, 0.11643084682819752, -0.02203736830202842, 0.004606173694240504, 0.017386414160833825, -0.0007294372217511898, -0.0025455415820764423, 0.5602899671373968, 0.045864031672659816, 0.2148281466324774, 0.015043302013707264, 0.03582630212241413, 0.22756920635230476, -0.11934918013356065, -0.02655400398394793, 0.009294538706134807, -0.05071481457237481, -0.0912637333980836, 0.12477143994898514], [-3.9120034962643513, -0.006845261321084661, -0.0001740003191720705, -0.006981375554519428, 0.04383540265142769, 0.01971142538334052, 0.007093602636189618, 0.010125635691531002, -0.0057815010932397454, -0.017975378828175334, 0.07052255564532194, -0.06475121864331439, 0.11959317507630894, -0.02547524751168377, 0.005290554561693224, 0.017728437351997556, -0.0007889575424382558, -0.0023719906470043724, 1.107866790169746, 0.025859300228563156, 0.20058091627256633, 0.02771868728218632, 0.0361446174687125, -0.01761858124711505, -0.13999527174641926, 0.006098317577314816, 0.012934584329460413, -0.11828284580249976, -1.0298001218336432, 0.21624284011071546], [-5.308197539996796, -0.005181756621004182, 0.0022202789262882106, -0.016160275038027454, 0.031161161610477873, 0.02132606807064324, 0.007972609322526704, 0.008688584449538652, -0.0016372384404871403, -0.009752804218493468, 0.06799244451405405, -0.005927937892544069, 0.13255276138792546, -0.01911685929709357, 0.004470717327232978, 0.021382167247563928, -0.0008266796500301034, -0.0023215811302643333, 1.3279376212519134, 0.04757896529292694, 0.16537478776437808, 0.024896863194829692, 0.058475468389504806, -0.060225589694465835, -0.23301606891078588, 0.0019962051579622913, 0.013711314568220239, -0.11228700230717795, -1.3052806855388517, 0.17460348294651915], [-7.362127463287626, -0.006733992744910877, -1.8060478805123262e-05, -0.028164879112148954, 0.01709019845089331, 0.016353862184743228, 0.005852108233473237, 0.014655436130718617, -0.000754254289313788, -0.0009605322907672158, 0.13110878563727124, 0.040849490805317745, 0.15542174103601356, -0.00672048369741612, 0.00489878932006811, 0.019282124212120125, -0.0007301652603682518, -0.001442660230340672, 1.7639470209967907, 0.05683135689169051, 0.185062355063793, 0.02379453580778874, 0.039186992292453135, -0.029066375340361987, -0.215518599232783, 0.022599396587904524, 0.016549612825523235, -0.13779587341856325, -2.1099040547935672, 0.054384084048938436]]], [[0.30892968207121485, -0.003931341292389799, -0.0018260710880077529, -0.00017507175821696773, 0.004010978026694251, -0.021999149306796643, 0.004608723453034082, 0.0037573039452680466, -0.004119966996945771, -0.004279328721752557, -0.03108531706502339, 0.017854470879678078, 0.067283092837631, -0.006520648661916659, -0.0032807316804108707, 0.017401636367542897, -3.748631052927758e-05, 0.03542972130570839, 0.39499194660117176, -0.02860096163949678, 0.12639979482343827, 0.0034579920220689287, 0.08774144927854141, -0.10455720508518669, -0.058738214458051635, 0.01793266362905376, -0.001972957477297044, 0.027138152881880026], [[-1.255022877775534, 0.007001807954632905, -0.0025816222815075464, -0.003431153525256547, 0.01705514934103555, -0.04646205515863801, 0.00819343682913356, 0.009609926176222909, -0.008463163815265932, -0.007696352838155467, -0.0971175763528015, -0.03342055853244943, 0.09867291288406056, -0.01263897244336731, -0.003144355569340679, 0.031158709538112908, -0.00046809018000229996, 0.04098093974002599, 0.7007493570945547, -0.043008008315854225, 0.03927881710160403, 0.006614548505156219, 0.09743340534536063, 0.1970100616598038, -0.11701384962374996, -0.027641944317026653, -0.0006610681892143543, -0.03371812469394044, -0.03311816685823682, 0.12798964891158945], [-2.7707402227440534, 0.0038455646786073683, -0.003082035260940064, -0.005549566629852232, 0.02604566315747857, -0.05288696710782466, 0.00769852842248506, 0.00777972742705578, -0.0060874976714877585, -0.008925114895025104, -0.059402205192632895, -0.04269608066464429, 0.10813156146514512, -0.012211481017666814, -0.005424795029544695, 0.04286033169930127, -0.0006431214379151646, 0.037970202461096954, 1.3931317645828905, -0.014123982683470763, 0.03276279178591929, 0.0036541570661755593, 0.15912541918049522, -0.09304503364288631, -0.05650602258621987, 0.01081901380757143, -0.0016596146479731515, -0.1567983814076884, -1.0303570301131104, 0.1626322908886945], [-3.835668420618175, 0.00818464121947261, -0.0009333529635796939, -0.015670583855898732, 0.03115953930010129, -0.0316143088150588, 0.01030939033443735, 0.009144283920281621, -0.010192661040206856, -0.01230276825310607, -0.11707468940611897, 0.09555979669162153, 0.0731124343007743, -0.0006980681109764334, -0.007475599309955012, 0.05441330112817439, -0.0007767643719517175, 0.03885185866685107, 1.5421978716772125, -0.04072614248400421, -0.020464390551612123, 0.005168962794714336, 0.16022889360100215, -0.05867474279590314, -0.018482841837991235, 0.016777510450878406, -0.005902107020518051, -0.15014634266900648, -1.0130221047057963, 0.16960115661166705], [-5.741919324521563, 0.007782852882779118, 0.0008388028553702558, -0.02468013070408872, 0.04357680144914706, -0.024596810680919894, 0.00901509563276456, 0.00352676988168024, -0.009506704812350143, -0.012052699056504133, -0.22222778642588478, 0.0966832961363481, 0.2108432301186002, 0.009370796002875742, -0.008716830378279227, 0.06202270331729563, -0.0008446879979166063, 0.044718361852920274, 1.973650777168143, -0.025590429195035916, -0.06533542234826822, 0.01211048767242152, 0.09044417822569574, -0.03473627902921227, -0.05613755517885764, 0.0174474941372368, -0.005244963827534772, -0.18597017771340849, -1.1893050914771228, 0.14436472030299194], [-6.969533118153949, -0.028366214181614273, 0.0011644316476920478, 0.0122470437332373, 0.03722267074035957, -0.018822725856014178, 0.013925806258878614, -0.003748768143196883, -0.012266213569868937, -0.002391361245736059, -0.6858443051523863, 0.5767815963077708, 0.4250797683413321, 0.015823240011438568, -0.011461538133086861, 0.07321721056315013, -0.0009968845121477643, 0.0556073521120639, 1.5849067904414278, -0.05962851007141218, 0.30616077561817545, -0.00524851057096727, 0.14112068271085995, 0.062248116287247614, -0.016935045052476567, -0.0031985890408614596, -0.006069063591615567, -0.1752657494978179, -1.8759365704402051, 0.18738859132049054]]]], [[4.6120282456218495, 4.532621769677895, 0.06825258558066827, 0.06717031323686096, 7], [0.9178261401149285, 0.9136968829563146, 0.11511590160777602, 0.11407598906956841, 5], [1.8929838839436224, 1.8717676585699088, 0.09742204651546645, 0.0961733289399682, 5], [1.3597726244801427, 1.348458098674425, 0.08470463514488323, 0.08378655774544565, 5], [0.5133543220442597, 0.5133543220442597, 0.09718464970249012, 0.09671880397970412, 3], [0.7268090041059334, 0.7245334296166787, 0.14402360145902107, 0.14344047598524678, 3], [6.004411661509527, 5.870970428015389, 0.07597251125213962, 0.07458865008711334, 8], [0.10163222887883604, 0.10163222887883604, 0.05531002182418389, 0.05493396267881159, 1], [0.0077057097444675395, 0.0077057097444675395, 0.004522080938990097, 0.004499888708888618, 1], [5.933742101541221, 5.417971329139924, 0.08686325170660636, 0.08216381962444472, 6], [5.39368098462654, 4.961115221821979, 0.07238528757081142, 0.06847811172922524, 6], [2.777951517647947, 2.565336047254491, 0.120810897010637, 0.11348429218730897, 5], [0.9634497206794689, 0.94013035369305, 0.1520523244207727, 0.14528885727167132, 4], [0.9221509881170523, 0.8956338244562845, 0.12047575007947182, 0.11392163182540654, 5]]]
def values84(p):
 pts,reb,ast,pm,fga,fta,to,three,stl,blk=p[4:]
 count=sum(x>=10 for x in (pts,reb,ast,stl,blk))
 return [pts,three,reb,ast,blk,stl,pts+reb+ast,int(count>=2),int(count>=3),pts+reb,pts+ast,reb+ast,stl+blk,to]
def shared84(g,report):
 usage={};lost=[]
 for r in g[-10:]:
  for p in r[6]:
   if report.get(p[1],'').lower() in ('out','suspended','doubtful'):
    lost.append(p)
 return [sum(p[2] for p in lost)/min(len(g),10),sum(p[8]+.44*p[9]+p[10] for p in lost)/min(len(g),10)]
def role84(rows,m,home,miss):
 f=lambda v:sum(v)/len(v)
 times=[p[2] for p in rows]
 starts=[int(p[3]) for p in rows]
 mean=f(times);last=f(times[-5:])
 return [m,len(rows),mean,last,float(home),times[-1],f(times[-2:]),max(times[-10:]),min(times[-5:]),f(starts),f(starts[-5:]),starts[-1],f([(x-last)**2 for x in times[-5:]])**.5,miss[0],miss[1],last*miss[1],f([p[8]+.44*p[9]+p[10] for p in rows[-5:]])]
def item84(v,m,avgm):
 a=sum(v)/len(v);r=sum(v[-5:])/5
 return [a,r,a*m/max(1,avgm),v[-1],sum(v[-10:])/min(len(v),10),(sum((x-a)**2 for x in v)/len(v))**.5, min(v),max(v)]
def tune84(markets,rows,m,opp,home,miss,hits):
 x=role84(rows,m,home,miss)
 def dot(w,v):return w[0]+sum(a*b for a,b in zip(w[1:],v))
 for k,v in enumerate(zip(*(values84(p) for p in rows))):
  a=item84(v,m,x[2]);b=x+a+[opp[k if k<9 else 0],a[0]**2]
  w,ws=models84[k]
  if w:markets[k][0]=round(max(0,dot(w,b)),1)
  labels=[];rates=[]
  for j,(s,u) in enumerate(zip(markets[k][1],ws)):
   label,p=s.split();labels.append(label)
   h=float(hits[k][j].split()[1][:-1])/100
   r=(h*len(rows)+.5)/(len(rows)+1)
   rates.append(sigmoid(dot(u,b+[h,math.log(r/(1-r))])) if u else float(p[:-1])/100)
  markets[k][1]=[l+' '+format(p,'.1%') for l,p in zip(labels,sorted(rates,reverse=True))]
 return round(min(42,max(1,dot(minutes84,x))),1)
def audit84():
 labels=['Points','Threes','Rebounds','Assists','Blocks','Steals','PRA','Double-double','Triple-double','PTS + REB','PTS + AST','REB + AST','STL + BLK','Turnovers']
 out='<details><summary>Player forecast test · 32,716 appearances</summary><p>Trained through June 2024, selected on the following season and replayed July 2025 through Dec 28, 2026. Includes players who appeared with at least five prior games. Missed games and players without projections are excluded. Lower is better for average absolute error and Brier probability error. Historical results can differ from live forecasts.</p>'
 return out+table(['Stat','Prior error','Updated error','Prior Brier','Updated Brier'],[['Minutes','5.93','4.57','—','—']]+[[labels[k],*(['—','—'] if k in (7,8) else [f'{a:.3f}',f'{b:.3f}']),f'{c:.5f}',f'{d:.5f}'] for k,(a,b,c,d,n) in enumerate(metrics84)])+'</details>'

# A stronger threshold implies the weaker one. Project violating pairs onto equality.
def reconcile103(l,lines):
 keys=[(int(j),int(n)) for j,n,p in lines]
 pairs=edges103(l,tuple(keys))
 values=[p for j,n,p in lines]
 for _ in range(40):
  gap=0
  for a,b in pairs:
   if values[a]>values[b]:
    gap=max(gap,values[a]-values[b])
    values[a]=values[b]=(values[a]+values[b])/2
  if gap<1e-10:break
 return values
import functools
@functools.lru_cache(128)
def edges103(l,keys):
 # Mapping from event to implied targets with minimum multipliers.
 implications={0:{6:1,9:1,10:1},1:{0:3,6:3,9:3,10:3},2:{6:1,9:1,11:1},3:{6:1,10:1,11:1},4:{12:1},5:{12:1},8:{7:1},9:{6:1},10:{6:1},11:{6:1}} if 103<=l<=106 else {0:{2:1},1:{2:1}} if l==107 else {0:{2:1},1:{2:1},3:{0:1,2:4,4:1,5:1}} if l==108 else {}
 def label(j):
  return j if 103<=l<=106 else (limits92 if l==108 else targets90 if l==107 else limits91)[j][0]
 return [(a,b) for a,(j,n) in enumerate(keys) for b,(k,m) in enumerate(keys) if (label(j)==label(k) and n>m) or n*implications.get(j,{}).get(k,0)>=m]
def nba103(markets):
 lines=[(j,int(label.split()[0].rstrip('+')),float(label.split()[1].rstrip('%'))/100) for j,(_,rates) in enumerate(markets) for label in rates]
 values=iter(reconcile103(103,lines))
 for _,rates in markets:
  for i,s in enumerate(rates):rates[i]=s.split()[0]+' '+format(next(values),'.1%')
def unify103(l,v):
 if l in labs89:v[-1]=reconcile103(l,[(j,levels89[j],p) for j,p in enumerate(v[-1])])
 else:
  limits=limits92 if l==108 else targets90 if l==107 else limits91
  z=reconcile103(l,[(j,limits[j][1],p) for j,p in v[-1]])
  v[-1]=[[j,p] for (j,_),p in zip(v[-1],z)]

def prop79(g,report,opp=None,home=False,line=None):
 line=line or {}
 starters={norm78(n) for n in line.get('starters',[])}
 if line.get('inactive'):
  inactive={norm78(n) for n in line['inactive']}
  report={**report,**{p[1]:'Out' for r in g[-10:] for p in r[6] if norm78(p[1]) in inactive}}
 miss=shared84(g,report) if g else [0,0]
 slots,_,total=rotation(g,report)
 out=[]
 for name,m,*_ in slots:
  rows=[p for game in g[-35:] for p in game[6] if p[1]==name and p[2]>0]
  if not rows:continue
  wt=[.975**j/(1+((p[2]-m)/9)**2) for j,p in enumerate(reversed(rows))]
  vals=[]
  for p in reversed(rows):
   pts,reb,ast,three,stl,blk=[p[k] for k in (4,5,6,11,12,13)]
   doubles=sum(v>=10 for v in (pts,reb,ast,stl,blk))
   vals.append([pts,three,reb,ast,blk,stl,pts+reb+ast,int(doubles>=2),int(doubles>=3)])
  def avg(v):return sum(x*w for x,w in zip(v,wt))/sum(wt)
  scale=m/max(1,avg([p[2] for p in reversed(rows)]))
  markets=[]
  for col,limits in zip(zip(*vals),[(10,15,20,25,30,35,40),(1,2,3,4,5),(4,6,8,10,12),(2,4,6,8,10),(1,2,3),(1,2,3),(15,20,25,30,35,40,45,50),(1,),(1,)]):
   markets.append([round(avg(col)*scale,1),[f'{k}+ {avg([v>=k for v in col]):.0%}' for k in limits]])
  hits=[r[1] for r in markets]
  if opp is not None:adjust80(markets,round(m,1),rows,opp,home)
  markets+=extra83(rows,m)
  est=round(m,1)
  if opp is not None and len(rows)>=5:
   est=tune84(markets,rows,est,opp,home,miss,hits+[r[1] for r in markets[9:]])
  status=report.get(name,'')
  if norm78(name) in starters:status='Confirmed starter' if line.get('confirmed') else 'Expected starter '+status
  if len(rows)>=5:nba103(markets)
  out.append([name,status,est,len(rows),markets])
 return out,round(total)
labstyle="""<style>
#lab .deck{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(100%,355px),1fr));align-items:start}
#lab .game{padding:18px;border-radius:18px;background:linear-gradient(135deg,#192535,#111923);font-variant-numeric:tabular-nums}
#lab .game:has(>details[open]){grid-column:1/-1;border-color:#417666}
#lab .spread{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px}
#lab .duel{display:grid;grid-template-columns:42px minmax(0,1fr) auto auto;align-items:center;gap:10px;margin:14px 0}
#lab .club{font-weight:650;font-size:16px;line-height:1.24}
#lab .code{font-size:11px;letter-spacing:.7px;border-radius:9px;text-align:center;background:#263549;padding:10px 0;color:#c3d3e7}
#lab .pct{font-weight:700;font-size:24px;letter-spacing:-.7px}
#lab .pick .pct,#lab .pick .code{color:#71ebc6}
#lab .pick .code{background:#143e39}
#lab .rail{border-radius:8px;height:6px;background:#41516b;overflow:hidden}
#lab .rail div{background:#64e9be;height:100%}
#lab .note{font-size:12px;color:#adbed2;margin:10px 0 14px}
#lab .game>details{border-top:1px solid #304054;margin:0}
#lab .game>details>summary{font-weight:600;color:#d5e4f7;padding:12px 0}
#lab .game>details:first-of-type>summary{color:var(--mint)}
#lab .game a.box{font-size:12px;color:#b4cafa;text-decoration:underline}
#lab .chooser{display:flex;gap:5px;flex-wrap:wrap;align-items:center;margin:18px 0}
#lab .chooser input{flex:1;min-width:150px}
#lab .chip{padding:4px 9px;border-radius:20px;color:#bfd0e7;background:#263448;font-weight:600;font-size:12px}
#lab .game[hidden],#lab [hidden]{display:none}
#lab .player{margin:0;border-bottom:1px solid #293b50}
#lab .player summary{display:grid;grid-template-columns:minmax(120px,2fr) repeat(4,minmax(36px,1fr));gap:4px;align-items:center;color:#e7f1fc}
#lab .player summary span{text-align:right}
#lab .player small{letter-spacing:.4px;font-size:10px}
#lab .player summary::-webkit-details-marker{display:none}
#lab .player summary b:before{content:'+ ';color:var(--mint)}
#lab .player[open] summary b:before{content:'− '}
#lab .rates{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 13px}
#lab .rates span{background:#233247;padding:6px 10px;border-radius:8px}
#lab .rates b{color:var(--mint);margin-left:6px}
#lab .audit{border-top:1px solid var(--edge);margin:22px 0}
@media(max-width:500px){#lab .game{padding:13px}#lab .club{font-size:14px}#lab .pct{font-size:21px}#lab .player summary{font-size:12px;grid-template-columns:minmax(95px,2fr) repeat(4,1fr)}#lab .duel{gap:6px}#lab .chooser input{flex-basis:100%}}
</style>"""
def labclock(value):
 try:return datetime.datetime.fromisoformat(value.replace('Z','+00:00')).astimezone().strftime('%I:%M %p').lstrip('0')
 except Exception:return 'Unknown time'
def deck82(store,saved,events):
 tables={r[0] for r in store.execute("select name from sqlite_master where type='table'")}
 cards=[];won=done=0
 codes=dict(zip('Hawks Celtics Nets Hornets Bulls Cavaliers Mavericks Nuggets Pistons Warriors Rockets Pacers Clippers Lakers Grizzlies Heat Bucks Timberwolves Pelicans Knicks Thunder Magic 76ers Suns Blazers Kings Spurs Raptors Jazz Wizards'.split(),'ATL BOS BKN CHA CHI CLE DAL DEN DET GSW HOU IND LAC LAL MEM MIA MIL MIN NOP NYK OKC ORL PHI PHX POR SAC SAS TOR UTA WAS'.split()))
 for uid,start,h,o,orig,x,y in saved:
  rec=store.execute('select prob,detail,created from shadow2 where uid=?',(uid,)).fetchone() if 'shadow2' in tables else None
  adv=store.execute('select prob,created,both,baseline,reports from nba_forecast21 where uid=? order by created desc limit 1',(uid,)).fetchone() if 'nba_forecast21' in tables else None
  p=adv[0] if adv else rec[0] if rec else orig
  finalrow=locked96(store,103,uid)
  if finalrow:
   actual=store.execute('select raw,stamp,info from card83 where uid=? order by stamp desc limit 1',(uid,)).fetchone()
   if actual:p=actual[0]
  snap=props83(store,uid,start)
  c=events.get(uid,{}).get('competitions',[{}])[0]
  state=c.get('status',{}).get('type',{}).get('state','')
  status=game_status(c) if state=='in' else 'Pregame' if state=='pre' else 'Awaiting final'
  if x is not None:
   state='post';correct=(x>y)==(p>=.5);won+=correct;done+=1
   status='Final · '+('Correct' if correct else 'Miss')
  players=' '.join(r[0] for _,(roster,_),_ in snap[1] for r in roster) if snap else ''
  code=lambda t:codes.get(t.split()[-1],t[:3].upper())
  card=f'<article class="game" id="match{uid}" data-state="{e(state)}" data-team="{e(o+" "+h+" "+code(o)+" "+code(h))}" data-players="{e(players)}"><div class="spread"><small>{labclock(start)} · Local</small><span class="chip">{status}</span></div>'
  for t,ch,role,pts in [(o,1-p,'Away',y),(h,p,'Home',x)]:
   card+='<div class="duel'+(' pick' if ch>.5 else '')+'"><b class="code">'+e(code(t))+'</b><div class="club">'+e(t)+'<small>'+role+'</small></div><b>'+('' if pts is None else str(pts))+'</b><span class="pct">'+f'{ch:.1%}</span></div>'
  note=('Availability included' if adv[2] else 'No availability adjustment')+' · '+labclock(adv[1]) if adv else 'Team stats only' if rec else 'Results only'
  if finalrow:note='Final pregame estimate · '+labclock(finalrow[0])
  favorite=code(h) if p>.5 else code(o) if p<.5 else 'Even'
  card+=f'<div class="rail" aria-label="{e(favorite)} · {max(p,1-p):.1%}"><div style="width:{max(p,1-p):.2%}"></div></div><div class="spread note"><span>{note}</span><a class="box" href="?live=nba&amp;event={uid}">Game details ↗</a></div>'
  if state=='in':card+=f'<p><a class="box" href="?court85={uid}">Live court and forecasts ↗</a></p>'
  card+=badge96(store,103,uid,start)
  if snap:card+=player82(snap)
  else:card+='<p>No pregame player snapshot saved.</p>'
  card+=detail83(store,uid,h,o)+context85(store,uid)
  card+='<details><summary>How the forecast was made</summary>'
  if finalrow:
   card+='<p>Final forecast uses the latest saved team and rotation snapshot. Availability adjustments require information for both teams.</p>'
  elif adv:
   card+=f'<p>Opponent-adjusted margins and recent player rotations put {e(h)} at {adv[3]:.1%} before availability adjustments.</p>'
   if adv[2]:
    card+=f'<p>Reported availability moved the home estimate by {(p-adv[3])*100:+.1f} percentage points.</p>'
    for t,r in zip([h,o],json.loads(adv[4])):card+='<p><b>'+e(t)+'</b> · '+(', '.join(e(n)+' ('+e(v)+')' for n,v in r.items()) or 'No entries')+'</p>'
   card+='<details><summary>Full forecast inputs</summary>'+card78(store,uid,h,o,x,y)+'</details>'
  elif rec:card+='<p>Based on prior team and player box scores, scoring margins, rest and estimated travel.</p>'
  else:card+='<p>Only the original results-based estimate was saved. It uses team strength, scoring margins, home court and back-to-backs.</p>'
  compare=[]
  for label,val in [('Results · V1',orig),('Team stats · V2',rec[0] if rec else None),('Rotation · V2.1',adv[0] if adv else None)]:
   if val is not None:compare.append([label,f'{1-val:.1%}',f'{val:.1%}'])
  if len(compare)==1 or finalrow:
   cards.append(card+'</details></article>');continue
  card+='</details><details><summary>Compare models</summary>'+table(['Model',e(code(o)),e(code(h))],compare)
  if rec:
   extra=store.execute('select detail from roster2 where uid=? order by created desc limit 1',(uid,)).fetchone() if 'roster2' in tables else None
   card+='<details><summary>Team model score estimate and analysis</summary>'+(extra[0] if extra else rec[1])+'</details>'
  cards.append(card+'</details></article>')
 if not cards:return '<p>No saved forecasts. Open NBA Lab before tipoff with a current archive.</p>'
 return f'<div class="spread"><h2>{len(cards)} saved matchups</h2><span class="chip">'+(f'{won} correct in {done} finals' if done else 'Pregame win chances')+'</span></div><div class="deck">'+''.join(cards)+'</div><p id="noGames" hidden>No matching games.</p>'

propfirst79=json.loads(zlib.decompress(base64.b64decode('eNrNfVtz3Eay5l9BOGJjHubYgboX5k0Xj21dbK2pGMeZ2XmASFjsYbPB0xfJ9Mb+923cMrORhSIAgmo97I6OTFJNJKoq68vv8n+/0anIRCqF+OZvyb++kam03wr5rczeS/U3Y/9m/F/T9G9pmvyfQ5p+cMn3F+9+TthXCfXPb/4r+de/vnlxvbrMP5bJ88N6vav/6l/f/LTL88vkl5tyWx7/5pvj/5P+O/VfiRLVf8++q/7nG5H+NdH+f1VfIMxfEyHrP8rj36bNn0z3JwV/p+DvdPN3//738UeJ6mcff+BfE6uab/1ropofp/56/OjNNxz/tfoPBr9Rfaerbzz+J9V8EHv8HK7+k+/+IQH/uJD0n8yq7zz+jYEfL3T3M9Lgj6i/MYXP2n6u44/w3UfFn562X2RM90XCdl9VPanmy3Tz+avHpy08vvY3qJ6feej5VX+CvzMnn7P7CAN/U//dN2/zfb471v7PYr3aYa1FV2thvvNdsbMUim3Ip83g07pR1ZbfyfZzeN89HAfV1rorR9ZVW7ffqJuaHf+TE12lZNaVqn2+4XLLpmrHv7Gu+/lSdT/EDpdbtO86fGP1ahqopIBna9ov03LwrZCy+QWqB5jhA7QWHmD7ElRP0D1NvV+Vu+vkh9XVVXHfVdtVFZZZs7KzrthG4spWWOzJK7v7DA6eS1sy1b3dGn4d/D7bPM/jf/JYJdmVSWOdpIRam/Z7ffN+VUsuxbXd/vH4czz+HA8/Ryl4arr9xArWN3zgQLlt90WalVt/Z6HcBsuNq1vjgpEanmL7uKvH6KHgAgqOn6FbRtLAX3UvqyAl/3l1mbxY53/sy01XclP9klL0Sq4cltzP3sxPXrvm0aTk0QwWXHQFh7WtYV0KA4XSUG8N75hp661s9/PViJ2cbNIa3k1J3s3217Gs1Ibt9659IaqiCnh0bVGrZ5fBs9OzF7aOLeyfy+1tvknelZ+L9bqrs/7OdXU+fkTZFbpbDNXHdbi4Fe7kAj9ve65XHxhfTAX7avdRMtE9nfYFV/BCVXut7Qou0tNv1fCYBqvFjm7f7eVwVgg4/lXs6O5WjHCDpUzb9UB7EQlbue8+fHcunK7t7mEa/J4UDpp6bWt4hA5qruZu5u+3RfKq3BRwcMtqXbcHt8Z6k4O73TqrD2smL2zFdsYRK1s25dLwbWPrbGAf9/AeOQt1hjavfabt5tCvNDaUw02alYEmTeCpLaHU2ON25xlu2I/r0qKL+/nh6uo++XFVrK/aUgtfb+H1qS1S0pDjHt7tPmnX4FSfFRsMEW3RuvMtg0dj4YDTCpZ1xpa1gmWtoVa6K5Uc15EbPLWhz4Nqxzpy/LB8WXu+2cPba7vPYNqnf9qQS2x7BK4Vj6saHqAIHNgTF/W7fL9dXd4kv63W61V+263t4/5tqxVeFZz05BLbtPQR969uuTjYxTWsF2FOT1XD3pPT+5cYt4l3i1vD4jajrl/QefGVrVixreUne/ejMjyzBdZaj392j+3Ffy7z5Pvdrth8PBRdleuPLl1T5RQ28AWKjE8OV4AYtX/DHVvHL0y9EqfQl7UtBPz0h0oMXawNnTO930Y5vnl3F2yHFy4x68k9tsT/zC+vkxflcSVvuoXsqp5M1Bt3t82m3Tv82ArD1UXxCqvBCgu4V7eLxHbb14MVdm2FJfx0O6rCvBHTvMLwGpjB18BgG6bPUd83RbnJt1fJ2+NmXWyhwro6oKsKK9J0405tHlFiuPQBdiLHrGHotR1UGDplEy2x7UosTmG4sTCZEoOACPlt4Ivg8qChxA7WMN5V/Jer8atye3W8Wf2Yf77BVVwDFF2NYZ8WuIztEssYN2pYHtnpaWkoIOC6jXpSn40lVunMfTqN7NPwRZotdQnAnoIOO9Cziqeu8Mt8tb7fJBef81UHkZjqoYi0bq+x21pml4YnIkJ3k4El3Fbp4dqwRivtqgunsJ9UXR8pLqxfNbjIFWLc6hxb9Kv8/nj6JhdFtUPvoLzHr2zPYKiuWKbNcl0vDatCIICoe1cbw9b95AqncHHSclorPWr9wmZkg5tRu4DhGJZnOYdf5OviQ3Vl2iHIWW0qosFC2l8Cr+018oWXeUkg+IeAut6b76E5MYgdwJWmPfSb2QhtXE8haQFTDB0BOtuCScAYNfxTYyuNGKZSw1s1/k4ygIfgFdkF4ZBucocXZ4X9t4bfTMPDngGIvNwWn5N3xf64oqHg9RSxvh+nWO90kSU9B9HGQk9dzt2oSttpx3H0U/ZeWzK3sBwYg+P4LJem9+WHInn2Ob/J28rWe6ppKqu+hsoqhnq0f3qwtt1hLMS8VsvHrsQpa7UCX2TPVtt/VxOJ9Pj/77eHoq70s/063+zzurfuuAcv749LOnmZb1bFujuuVX0JaIHtFG/NhH4gxZy7Qe+Mk461MWoQ/MpggWfwGmRQxHYKQudqsrnKtvMuzYeUHo5tAz9H4u2MTJsB8bSD8LaCdybD5gy+ynTnkbS42r0PTSkN9t8Sp9IGHqOJvhUUkhhe8q9Xm4+7/bHuf18Xt9WfsfC2w8OEwsI7HYK51exeTRkOCg8DJgpuWhqJCGrMBuCg7Bls7i6DqsNMQ+EPsRHiiRrauo/flsFv5PrtGp1MezIQ8qEzPIMHaEduBMCYiIKfq8ubYrVOnq2LP/LNVbH99rd8fQMYijI4ypISd/0Mr2Behz65TAOfnJeerA7YLB0MA3EC0cIspum02m/tBloawRQ5pvoKEFGPmDpU38f2/+5FNT5COuoOd4sviGOTy4ywEgieQkZEOLlUaXxyOfuI/2VzX9zkFcNs8/Hzoat5PWlrd3nbfswUdq0e70ji/FKYkcQjxU5RC92P6g+TDdlxPdzNMgBXHKx4i117OxETkqw2mFc7nIdLBqWrCEHBej7GcGxgbRRf8jCod+091+CJU/ftZJ/HMaYks60Mh1s2WnhFDtEIYnr4eCg2+z+Tl+V2313V6oXRUZBwlmlwk8e6u4l0MwGTAgdbooaVLiW/qkk2ylRwMAs9BjUV0MMjJUWkk5BxOdzoISfNOV5xmMQKiry40F3XBdhmbuS5Pu5aXm6L++T1andXYLFlfaSrepUTbM3gKpfzAXKJ+zpsgl0DA73CyRpPT0FIDTCKhQ/iERuC53Ja7g5B1ek0kFwyBCYwBxlDOCXL2xBcAxeLeAyK2j1TE511HT7cJ9//Z1X+Xm6x1tWd3DQLG2ByZRYZWgN9C1sd/fDtzQCQarHO0HhJHa2zYVjqOPzF8sGc7pMPyDXED/IYhCUTL3x4cpkr3Kg6vyovb5I3x54tX8PYuv5UzTjE4QZO6qwfcUe3jForBJkS9bjhyBZ2jC2sYawpBG2wB9ezQaBt3GBTM3wljSxoxaZeZPMGdoLxAXaCfmoU5tf8/lXysthsgBder+AGUW1vQMvhMIpN80cAMQK6sodg0OECwzxNTMTM9ZgCcwoxEl5hrOnPMxZZF5tTxLw+AXUPMDeLTK0VGyKYKQgq4iLTULZ0eQD14a8RSDoxc8iWj55mlttVvkn+vtpsivtvL25X+2sYibhuqPlkELmbBaROhcjl0xVY8aNaDJGEz4WQ/5r/nhfr5EW+24NCq66o+IpAcjGztmddvCnemc6Mj1f/J0j95CJSv1+262PbViZv84+ryw5uL3a35eYqeZ5vum5O2er1VvU+IQWe9C1kWR9ZhKeBkz9JJn+RF0rDjRyQCPjhCn521aADx0Uh+NZ17wqAGGGCGAoD37ozP8Om0Y8C34ByKoLEyb5uIA1iyc311BMJGD7DjNzJgyiMXHbAtl3t9scj4ipPLlbrTzlirgo45RY3EY91N0QKNhVtVwBi0rIjngVXKgV3c9l7ZTR8ghPE3QeG5gFauZvJjhCR3cKzfj9jaLskrR7iMBZ3FeEDpHK9pIDg2WZ/XW7uk+fr/PKmK3fd77WzFYO3NkKR0D4Et/qR93M3CncDZZDlF3TAxrULADEhyYhia9wBEqNNQE+mONique5HnWqPBKgIUUCsGri8G6oBScKrEEnC4FapcK8UYmLR1cMt/sXhI47Taiy6xd4MrnCLfUIYKSTokQ3MgyyTgxFaDNLzJZP2ZnAb6jpBJ7neU9rIZd3gvg5Yq0XpiQrIhDyfTsrISC3jvxOK0zME2EEm5HDZGHyGBrdJTXgxOEgVqB6xUHMbvHkOF/23YnNVrKvecLsvtsmr7Xdd85/VM/S0xV1huRsySsXPLXB3UiO7xIBuTpFhxUCf6KFPzKDymQxMVsgUPeNKQBT6jlF1E4FIyrFDxZEn1BiYPnlVClzrRB9GCi+zAM5+oqUcAcmR4X9wmnpTrvPkH4fL4lPd2rVjlUr+WaNyHtu4lpDdK/h8zRCq53A4hTxHVnCHSx0H39B+KXtCd2gL7k61KEi209AaDYIDg/p8OcSNQWQV1a/kF/fEtAE3S+VDbfAT3f9eH6tcaX37S7y5A8qWLQEVd9jAySxk3CCm+nTgqFEhtzUb5rZqWOUWSY/QfYk0at3Q7e/tFPSk5uKRFGZy7CMbm32VJNdCR0bQWWiNiyxEelwCsis+lZt2Y++A9/rEbQYsRIdARmmPuPbz3lYKOmVsa9EfmwoYm04FZWFoms2corkHeW8ne7niWhPJuerkfvv0oOxtXh3dRIYgK1CgwWSBEKGXhdxFSJgxCLnLTklkJ+I6Yh6uQ9hEg9pecgca2NvlmRG7F2UlQqgAu3WxJ4i7aWUIZBB+PswOi/sALjJIWU6fQOj5MGinzgjaNct2VyS/ri6v8+0VFSBkndBToAxQLysh8qEJ4iAkC2t3osyz67qkP931x9bXRdYuMNJjzDYgN8hz1LfiKCZvy+3xPg1WG9XnFvZJRylCziOlTywuuiU9HeCeDV6vzzlK4YT0F8clvC73+yL5sdxuin1HSn++rYDzzanOtyUnZy1HFXyUMqIxIkhAWCFDfJ9kADKFBwg7pIc1hHeg9m7cSmSpMlrD5WqIzuTYLQuRci85Uo4MuBjRRRt+g9IMKtABkjJ8CoGwKSWq4mO0yIEw5GKNN2uJSqMscrWO8hV/zv9Mfi1WVwiaakBRPHbcHmtukeuiVchRyUb5a5o5rzioOOq+2k7cIJiVQdudQWfmATZ1OBppb6q1HAFYwaDk9ynnqI5iJms9bLVBwCEzbLXVIFTMVIlQkx1uB0aFKp6NYqjGtQg/bPNagvLsuNQ3CJ5VWLntY+UesRSDAhRFvIHkyNlIysUaSEdHViHetjTzwETDHZyImehErGvJPZzrCn6GG3Xj8oO8RcLPsxxjc4ieoRQBsQmjHpAT6kXH6ff5Jnmdr28+bIvNBvZ3WW+EzVq3iKYQIwe7QAtnJ7nkOWaLSBBulBx1RgRkV8dBGPo3oeOpjvnkKeYOhB6ONuJawNEWcsGmYLMMUJLtbPZiVHfSMNqSi8vrbXlFS12t77SBSlHvL0P6MjseEBg0GlSa2yulw/ZKeNnOxglNMraySRsQdv4Y817293zEUnx/N6e1pl5aSGGUIkAXkEsu7ONWvtn3nbSkQrIqISVrFTI89ZP55ykbEFqcgFnm3sFt8vRUthsMQaZ58Fh2cAs1bLOkIxgqGXBTfFl9QRvj8rDb5cnLVf4h3xcIh5sOHLVEaIC3NCHm+H49AmFxcAWnhrRw1FpsyzXu4ODvirRVdDEWdsQWjsU2Ke+/Mq4yM3yjd7iu4cR2+PwMwcKJyWA6+cSGJi2L4mnXFYel4jk+q8SDBHVJsUH3xF+L2BmHBKNq5E7umSILOQ1on4PduTrVnk2nKmOT5uDHI/VJptw4YiIubiKeYSkalacBf1uhA89PPZEpwOrqP/mmSC7ydX7Y4PjDol0ewDAyXURfotidBb0SpBk0pZdgp/ZQMz2Is02FYjhBzQ0buaC65ERG0U7j0WzLnANqu1gdb16v8tsCRQcgDZSkB08XUZZoTuxzfMIVwMkNsy7GQaQc5dWDUKoQccBuilkPd+j1fe9yYpl3Hk/EH/PjHevYge+L1eZDfnkNoy7i1wNYmj3jMMRzb9MA5dBHxiFzXT4yNseSU1wRyW7tA7eWJSocvWP9Wt5fFskvf/m5QIlYDZjLvvZg2WkIujjgCB+9hIcRc5FN7LgBN5mHmJsRiLnMIjwVf1ZHtTfHy1Ty9vLnolhDikT9TDppSfpE85Bg1sLgPCTti4cm6g/U041D1IN+iV+Z/kAtoj948yx5sV7d3TU+fHSu8tPm4za/RZZqNTnVbWwBXNw8atEsXjOlChCTkUbtA42dZfJ55PAKz0iqnISO/FI5akCuYcjmUNwAr5VCBM/HtMMZb1I4xITUNWIJQMx+QuYfLguZ/SgReIh+icihP46H//awO7H9aK7pgk7K8XAQ2Wz7BwnPDwcqWnLTD5JQoVgmCSqIVTpyhAZOL7CNaMXM7OftI+j/gKAMSk2AHizJOaHxASodTPlQs+HW6Pjs+bYsb5I35V3xZ1fu+uvA5QVWt8XkAuJgQGiV2ch6G0bX1sjjRwKDDtS7m6RYzy2ZpIy0fBKtGfvejxSZ0ZF8KVRJkBAKnl5gh8E6aZAHY33IHEmbkJVXNrHgPkpNrcz7LmpHp91J3FADyRB7FylCcUNivO1vj56PCVMaDT88N/zozTxPTLFHmXhJaBHMtEnKOE/djINwPKhCIW2CuKX4wMMTT0VBziu/tt/yj0iIaPKG2uE4sT4n8hJi5EPwYT2y1JaVGrPYpB2mHyuAZIxggxQVLbXn6NuC5roAuAouMIBfOyOC8uA+TgYp+mkmpM/zD/kp+UXWjUlDTaXiAh+aojzCAn3KeNRAzx9srmTE2gXXNJmOjvF2IQGBcpjMQkZmftjzg1jdGxk3bHoib5cftvlVcZ+8XIFKsMmobOpsEJeRy1i7wPvvOMU8jfgvCmbVJCwfapoI/qbUTKqqHIGlYzYNb9XJalbiLGzGfHvcuH8ot1donVxv1rpPdCAxcY9azJKhkkKNqbKKzcriUgLHNCOYPiZGUVuUfJwLCKGvUcM9IpdXX8jk5V1ltbnf48xEdECrxgHZMlCNi0hGYlDrPK8IZK2Zfl//kBxMjIDidNS0pp2XKO718gXX8k+7fJVfJ6/yyxtihN4czbYXIiUx3kAsQT2fAqbjjm2hPlKO6cBIusGkdE8y8tb8XbQRY1Ul+p6pGYJyKuTF9eQBJf+db1aXyetyk2+Sn1fF8W51nR92qAIj6KvGC9ays5MpjZgECT/221JMk5JMDQ0z/IYcyZSSwzu3w+mJOIvc4EV+m7T8hm56UjMZGkSUuGCLZTZtH7E3ETGEPZvp8OPnjU/YdGyUtV4gM0yddwBaWV8nb/PtfrUp1usVdV9rjmWSC5ctOiDLQnZ0g4eymiXjxBXsniBN6uHGS59xglLboBY3RfLzJv/PCkZjGRhzya/BmEt/WWMuwV1/ZlpzfU3RFT9trlb5Jk/e5Zc4znq2uaqCaX4ubj9UWsDTAUdNOBUS3wFHXFdUiFQ1lqgERjs+YFDi2DxLPTaZ2UHfTcIrMmjsHMzEDDFGV5GFriOCEcfdRFJ0VkLxgAllVyiCg+rwTDDyWtB0sxgSul7fJ78cPlRp3NRuxQMWakjRESDT+JGzAFXWjLK5JqY0IgCFQmqJOR1FamiUTliEdlQnria1ZgQh81wIIgIsec+BNBtyYiDs3SwUBmACaSVLXLo+rS7z5J+HD/klFlsGY0pkcIWLyd46swhMArpwDC3wAJN5rHX3MWXzIHveOkbyidaoThwpLNhP6kh0ILfdsMQtDxeLw8GBJeNqG/XWUYFqW2L98RBe9nOxo06qdUPebunUaUUErfKyifFyqCJwaHvgef66sH3Xa6IG8+PS5XqDU0md+HAwpsdEvUod2dADE8ys/1YIksntVNBLyQTiXXQgWm726n6X7y7zdXKxym+AkSJrl6p2M8/oBSwNxdE4ERqxD1j79c7wUDQJTjFd32xFB8zyMItMqkDBe/EWEqISUEh8EuNuYzbn6SA0RqAVFTHEdJSOin1dRiRhSOvROLQWLuSbJucaJP7yYZW8L+/uwHlFCmKGKZGxSGeZIVaKmSoTwieYcaM8oYfPb5xxjcueIikVfl5at5Rj0FLFzB40WmeBJMwS6ywbksuaJ9IRfPfqu+Tt5YtyU12+OwCthkm7/AKotUoXvX1PQ9BQKDSpN9dohwidv0t5AIKZV2e0fcONSumAXkSGJpnyS/vbX6zzzwQYb2aZWYOTYr4UNmlLpFQEhlyxKDnNxCIYJnZiUzoYRqKzacHOjn9SBnmHRjmhWSY048IFmOZqgSpH717P1/lNkfxW7JCJXN+7TAOjLWzM0m1xTk3CW3zfVGmkHVpHKcPrHMqApR3TkBkzIgoWNfzCczDtvFGwb/Lt9j75Od9c0rt1c9vKGjQcCIRu0WWMjBwzHAWqTtu3EznmSClBt4jFRLRURknxg5J83xeUEKdid6Z49uTHw++/w6BDoJ8h9tkukEIyPe3TMB4CwSFEBAnn1dVPCoUrJmixESFQGhl1wHWKEDjUovvzA9Xd5selexLtWZMEO09Dt6wSSHKuvCBk2odNDR23UMlGrV9lpk2noXoqYo0lmIA34953KlBi/eUW8POKMnbstAg6Uo9ghGtGHrA/y2XpBybkKfdgktBU08oO6JYZZwVqrviUkfrKiPcdN8gTPE3IBSxJl+D5inja2/Vmc5/8/bC9u76H+qY8KOqctpUduUROHWmJ/3ryHCEdoHH3xSnnaq9qsv7zbfkZbkjVB+pkfHj8LrJymfpRjFm43RA6m3jyir6KTy2u4hMPkvhP2LHi7Co+vYiK7+0qv10lPxb5vhPx5bfJs6viQ35f4sSz0vjIFi9FlzwXdEY0wXmdjeKlKWNdK0WGRYNpA5DjDCx+Dye9RQMtjebzIjs9aiV8+BNRlwDU1bFwkdC1IiTiA+mSCAz1ALcluq4Mn6L3IcTUorOSwrwOie9Ye46alDLD4d7gw9fxliy+ymsvrWebfbEvb8rD5vYO3oC6Qm2GlA0j5hmujQwbFmtCI52AOWYIYMYb7HAAgZAgEyDE4gxIwR5FmBbTvI2DK3E3Bs1gb7EoIMoCGTMZsxRBcyg02BEq5pZo+mCqJq7HFDmHP+ProfAJ13ov3Gschjy3ozSTEsMhfMQ2C5GJwFQt/7Sq3VH3l9eIqjZhV63Sj3g6kDwpEqAwg/dgWNQzUX5lEd6DZPYddhzvQQR4D8hNVwEfJyUiyYJueEyGcQTS9sE5KbDpz1xoB9BowSRVwFtNjrNginaGr9fHq/v76/L2jrgvNfaogs1FCcYa9P0jCRQi6pOpuU8mWlTBxq/B7UH0sonCHfxkuV8WVwz2MdSMU5ANF3gb9l44zPd2gcGoUqHJCQ4axZLN4rvjyi6SN/l2R+pd42+y9dJDLa8KSbft5AWeMsBVyRHMVKQfo1YPrVtUBFQnQ/CMC0dk0OJn8K6ejhqC441P4vQE2kcrQ2kjZLWYpwHWa0vUF+XmM9nOBQ7BPRKaJPZ0hE4rJtYaB6KZ4L6JRMbLBqLo0yPsRIAd1CO6Jx2dDt5Eao0MNsF1vEQlJHUofUs8PRu5jo56VWJwlKgzmpqYONK7SWLIMN/5VsAWjt0NCRGyLBeQO2QqrvEx0Q28W9RWcHNrFVShDKZGRQYpsbHpQJ3l+FDFR+N05YcP93VmFAS6i1rs11zTiO5P2gXig0ivi91ZytF2zV1WPHfdcFFGizg9MCS353toQWs2GbDD57TmNHqNdwtA3HU6x0X2sXhdS0H+bfXx42qzQ34DkFFNcEEvkRPlA2MVOWi/hVOVQILbOA895WZW2QWnA30hUUAOk52mFva8K74gveHl9nACuYvaYLQJJJFLywzAOdJMSJtBk0Q/UdRpWLtNtLuPttfwTNUpmMetRfqKPwcu+/a+lmjn2yt0o6+tg6Xs6YPMogVWAe2ciKxgBs5ChyxGjUXtvJk3HrQiQmvQg6FDRCJ0FoHf+9Vt8uOxuPnn4w0aaQ31ztyMzSSqOMUyJTZ8HJHRm8eDkzM/UwU200YvRiUe0X6TvDcxizLweCPb23JTJH8vN/vi8vJ6VYIPpsDgKMcpaEsQDYnDr54yY3Fxg7KlbDDhY4oxPpgP2qCdaxXXMs4u9Q3mZ1kXwJoi4LnsaNRPIp+ZmWK/R6Y1RhP9HhbyCmyjz6f1+z1f74oW316v813yNv9UbI9V7+R+L8ryrtgmf1/nHz92o/EUmGkE8T6ZemBH4Xwo2YiQ3BVOvoRisLdDgzvHQ3gD2QMZD4iCjluR8Bj0zTFA9Awp/mC/8NCVWbyIa80DZCw/fPwpKn9KicfsMDi7iURkcOyBPkkZMbHEh+kQ/zaYDKY0H9epsH9SN/bYrIr1sU/7/fdySxLCHBH+6YC/IQ3JMAFzJzeKoYi5rRixNpyznuHkE3O9YJ/XOLCQ6GbpTw/TU58VNyIdjDi2YV6C6l+m8I22AU45jF+lI8ETWSh4QpGpB24MKBRxUHUXmXrIqFDkn/llteOvqsDPXX55jYZongg+yRXM+mDd5+et47LHyZBj1NT0dFypAfyygGad2JhH85j1NL0njzuSnqPcOMI3HAz3gbR1qvdMA8DZEyVPvC23xZ9JxYOqUuGIwrdWJzabPdGEKQRV3AJMxvA4YXCL7zAVp7mDqcZLmUTFpxCnGzAqkUZA6v0tKRItQaba6TDhXBBJATWt9SF9r5jOeYP+RMQdWNbFh9aiA01MRYeJ04SwLGRiOtWkmOyTKc+VIdMPx/UjXYNHmCijrC1R/ucRjJ2LlgrJOzg49EO7APE8VKF6m9Csyz3RVS3f7FfJs/VVfpvjHLta280cOyXJ6yIUCKdmY+NEEe+pgfOgwaVg6l70VZIianAp+LRLTZMajHKttREnU0ccqXEKIkU0RkgtemnL/7OqFvbuOkf1X81TafzSSGSUzkLuh3byTs4dxsjMNzbEFvPcObDSVnNXPDvm9mYjF7Nu8fuMd3R4SSGRcBpv5yK0MT7VsZ3/0XfREo1q3zUyT1jUSsSzwcYuas/IXcRoXpxq9E58qDXLIRl5Se+knnjrE5M2cBmN/us2KZEx9RBc7YgpD/GhDgaDPREM81u+3h8v4S/W+f3+pD9r+EdNf0aHXibEV5CzuSnkzhLgpsjhschkGpJhEc0YBDfK7FJM02/zHDhy91Y6YF7z9IORJufxxWq3K0CMUEFujU4fUfNzqhEMW85u3FxzJuYmH/Y0HIO5kS37LGKEi2L7cVUmVzXHbFvkFDBv8XLFtURy9hIOYMySja0jiKqcuFlLtlnLxSUJsdCQlKPlMpBkLJ/qON5eHnbJRb4jvqW12sT1aqsWVZs4Jq8TkUQw8Ui0HHv3abUdMwnxY5zx1FckNzGLyE0u6ozX49F+3Bsu7g7gtXexL+6ujwf+i3y3h5Q5Vd+HVaNN8/hOZbhhOGxTNOEf24cWQC9dBjnnDsB3NGKQsG9kLJvAwaGtoBkXeFO3Adp5B8RlGE4FP8TB/U/j6SI0H/zqQaEpuY/CctGaIXaKvGdEu+HxSuRxG9Go3ZDIOxcIvNuY4V5cVHxYV8G/L67z27v84wbae1VjpKoLksJkb8JQNSHkfaxnj2UUVadjyUL+VIatYQZx4sRCcil0AISFdG95agI11oVNcW2p5XxkETHlIibnlI7sgpCcnH1vj8LuL4tPq03yj+r0QEJy3Y62KjOBi93ixV25ACY3+T6HTBLJ5SUCjhELyFrHYDRAP5duXI/vGSYneRdpYuX2jJyoOCQnAnf3DFEapJ+TOUsa1xos2i38Y3W5L7fJb8Xth3xz3+JyL/P7b9+X3x7/pyq+Q6WJJJf5k1GrDPmJebRkMwRlQlNQ6fkrgMw3ALaV4qR0jXzfgMas++OpyMwjWGfFaVw4/nsnNEk/rENQsIcSgQwcUEbx2DHH2bnd76+JjnVo1tr9uR62ohjBY6iYN8FhK3ca8tFompf36+Om/2O+vcORW21e0rowWhy1ZvgKkBw0TVwEEX0SZtwt3/B4AOSqOz51g+hAx6MibdS/S3P/LrQdMYGoSDkBvwtFTiFbF0atRIGS4RaQYdkd4joan6BUgVlrbBOQ8SnMtkJ2nm/v880egXnZNXgkdoqCOuoRW37GswNxy1fcVZcHjKGDIlo0CREds3YF13ravT8Q6B7Jigy5MApi2IbXQ3KHIGO3Jwfy3pcfVvmuWuHbFSGuHx+s6wlRtA9BePPTajBODrsfMSZmDLWfFj1WzUkX3k1ZNS83jvXMpI4O3UKEGx7E+IC6hkigswCVQi3DjxSEgRuzBvrL62PFkx+qVLndHYL09abbZF1IMmhd1qSPu+4Mu3uhg5ubKDCTTKgg9CRcQI0IG5MBfZk6FdP0VsoXpME2q/l4TX+ebzfFDgNrgCMliUp4WaZzgAWrIrBtOhPXA4ugdJoaZUwaPBM0KM5lN2dFbd/XBU5+LYorOntJkS0hsTk/HyqvobwYGSjNqAM6hR3bP/Z8dhG5gmRDtq8mkOjN4aZIXpfHBbwHB0YHly8iVVgUuZ1SXgkcdpXFFN8itn4nqlEU2389N+mTbNIaMOkTPENOfEmHr+3V8Wb19vJNfvh4vW4YTyd37QxNGSXJk1vUsQ+HV6O0ZTAyFwwdGXckY7PtlyO2O85wY4xGfWbPr8qr5bhVl8fTuFKYXa5w0JZ2AVREmbKsBXY2K6jIzpy02XnSozHSBTsoLhNntMzlMUVvi9u76+P5/MN29eef61UB0oX8Nrm4KzaXAKaoutluRycOL1ser9aGeLYT9FdMhc/x4UFjpgNB7Th4wPjulKdHjksqIqMTyS9tCi9tUkQ4uIHRiWVUPg3ngIJfnkRIUsce5MkYQn1DqyY59tWgHL0IolJcbVeXyYvyM0mnapy6VOvVJuIjM+rVbwLEzJPoFYppD4xNSKgn1l0xxYqHm5dDFJzYbnqEUOGd6Srv4Z8w+oG3ZwIVhvDxYbNXDEFVKZIqqFcbifRGNFqrUN2FCWTYKN6FRAv/uurR3x622/o87yHpqo6LzXpxscteuNGJXIwK+PaM56rsOK8PwaQqSLSyo/JixXBCO8Lmhjs6IZpGcHPCkxL2y53yr/L7Kv/gt2K97i7dUuJsnIzGNQn5xrbdzDZj87BodMDVJesH2GAysEEC+0R4Rc8UoOKdSw9RKk6spG3A7gOaOZLmRgK+ntzW5Z/55XXy/RXEH0iByVQZiTLB5eznuET3ntw0UYpkcCkhLZxGBLY1VszrAx1dxmmQJDuWiaRMR/JiXYC1DkUm4yQlQx2Qno+WRmchr4pt5br6wxZHIaKJQdC9Shti6pI+gs1suH0PPBoshkj702/040LSuR63nsGmaWLj7rj2wHP5keEmF27kgpZfPtL9Yl8cmzRSa5x0Eq4cNdqbX2wSAZ1xbWEMVHN8yjnRN1/MXddwSitLj5nBdc3VKCQdwZgQr+XJR14Xl+V+f5+8W90dr2IUPq2lhcI0QgUXstp7jCLF86BNPQZj605qzIG04xZ2t4lbNTFKkrv9DxJbaVKRCshNiQObIooUkiX59FD5/brcJj8Wm6vORQCL3fTfZKRNpGakL3PzdQqKMxhcpAMPAKo6liOpuSrFzlOlqGEonOzicpQJmxLBYfYSoOoD081PZRWKkdOMOdupzBzKw6mAdD7CRjJ2keaJphBmBHAu1ST3FwVlRjN047gZuqXYe2BA/OB4Uw9nnwiFPl06WOjsEY3ZKPD8RX5bVF5dz8vyT4DSan2wTJuYOZhge3KjDkqlRgJpuFBM4LQWgdbMnLKXT8K60bRaY7klLuuM8RY81ht9vzQ3v+dRvyYdLCUZBASaOAO2ez7ER3O4XDReuCTykgSS+8TIbtyH13u3uq9v80pHurvOL2/AoM13QiSSerMsfh5eMQ/GGk0F0D0zfhDTlEh6jNBMDtpdS6zzWWYkv6xXn1bF9tu3+R8VRJ6825a7OxJgJbvZtsBCm0XjjdAba1RKSud3jXbXX2RSMka2EhOc2a8xJcUulJKy/pwfbooieX5Ax6jXxfovxTr5Ld+CaKG+ujfwuyQCRpokTmSqNp5zH7vIh5CQ4aQUoUJRKZhxgrc7jfxlqRh/Gd0G9Kj7HTfCUEy3QPQqKTeU6g4LRdPjSQeNuI1BHrvCEYZ0J6ZbkbfMEIgwGpB2XyWkPT9styugQKn6XteOXYidusN+0KDJtlQBpd44RxHvAsxlOcIlzCO5Ea55StFQE0Zd7hxFMIjBwD0vm5YgH7jnZexFNugQ73DiApM2b4ItApF6EXewiXBdFo9K2BdNailKVVxn+0hmq8Iu0B0QQ7hQqVPeD3LzGOkmWkxAJMZc0ox+UM144i8T6v3R/vEsyaXPXiU/bItig/5fiqTdBNVn8ydpqOtA3w0Hb7+Gi7zkU1SFzMZsIn+16wP13CqLEX2gyIYveAYbQXqT/4IE1l8Ou9t8UyQvV8XmI4oQbOfFTJMwskBK7XyfN4JwihEptYThGEiJjktOHFOdYWS80sGf0T8CxfConAD0cthvRJDjWtugRlc8xvlrHER3vy4qhG67LbHWovOMERqRdy9DGiOVhRTFNpzA1Le9xIUNC8Gi1YfhMkMoeMZxFx0RlSro+30W4EYofpeXU8IuyChdc4MwACNSROl8FjyoEb3purtTakQGBdeYXRaiasX8oI4n9bPbAqdqTfaJa9gQPnBS2wUUJyjGDkQlBEC6bs6iLEPexaibvFCnuSqjb/JiRMRpOBegdYyRAe4y3mL0kxMhKsfe6zK5WN3uMCuh8uD2PT7r+cjpBIR1nKFkRqkPhJ93hTcj6oucV+7zZ5Ccfhao5od8e5+83x4X8Kn8IOs0RITSJPFOnc1JQ+8r6jJu3ifhBDVcRmRnuosYNlBZLqbYsh1J6D6N3RLyYoAh9ORj0tf57i7f5rvkVX5zuFyVG9AHegzFUEiBEMGpuJ54hQ4FNnoGnMhhbrrUE9ttzf1XXZzePgGPUw8PzizJkvchq+KQSYpcstIvyu1tfplU6XMUbDW91JNltmrHuhStntJS386iMo1bxpJVl32ROrPw4Hn5sVz/51D76t6QtLl61Nw3+DrfYYxqzy8sO3isv5c6a3Vf57eNqKStat1/i6+oqumXDcJYpqopumF/BWKSX27W+XV5W/kv7qvo38Pmqh6K1XZc13mt5f5YlIfdt8/WxR95+1/7oQgqJSc1cWuhE93MhTylrBnylKIEJYH8+hOFSdoL7zVUJi2YSf447MSgrR8GYzjD48BPgwv73BwX5Ob0+00f4DcBGpAhv2lELoZHTMJjSrDBeYfCdybATH2A+7ItrpK3ly9ycE9XGq2aJPHT9giZObwe6iw05bJReFQx2xv0ZTNwtdbg1AJ2Rwou19pMyiEkMy4xUd4vx4gJM3bNQEdteOVtEESxJAmceHPhExSLJkM/u8rvq1O9UxI2RnEtZmZItVXImIvQddxUOoSYcARkIfYLikoQR1GKDzQVnAM420LGlHAcdks5wIdcVENt4/pTD8uhVADNPEkmJKAZ3m00cfLEmabA7dJE602lT5HDvthUqEry22q9XuUArDRTrtaQjeRfGeRG6NniA2LGBVU3eFVNBwNl0a4FN3cEtcW4JY5W6iOZq3zQZYeZqyYLW8N3/ntQc6tCxDG9AMst3roXm02x3ycX+9V2/+eJ+xZUGzMSECoVbk4ELn30J06bFpeN4/Z7irHccDdWYxIxSE604gEo0ZxoyXjKKrKhC07b0zjxQlIM2SOzwB1cPakA4cfKfWuz2xcYgUKEgo4MONOQfb6Z7QQQDu58eFMHpWAGi9sTW1Xc1E0gAgWThP04jahhpHOOjZIM+EA0ssPIG7RVxcbNYt+mTIixYKjUNlJ02ImyeJrh/xyK5MV6RbPMRDPoFA2TFX0+lrF+4DJbOwYr71BUNVEviDiqnSkXnAavSe7jIgNmTF80sfKmXOfJ+/IOwBehMLGSdGoUQZ3vp0c8qlSI69kzT3RMaCLTiQhqxsxyhVgeKg846eF+BGt53oN7dC9+vHknL/LtYVee5mCIXomVXCSnrDvUXEBeIodjMIhhj+HD63FFJtaoPq407G04Yfe33paNpoBSMuFoRoKMVCje5sl1v6/K3XXycvUHkM9tJxgTyEgRi1r0KC6XFhHALWM5J2rcNq2Zmb6Ytk+7EUC5NBFesj4bL7n2bFldHvuvd0X+qRN121pQInrVTRetrgw3MoPaAsX2aB+8BA/C5HreKTyKkaAMJxpJLi4wZ5mDbMvyZlcbIl6v/iSqAoE5NumyKzg6HxysMJd7ptMWsDudhS9BSRi1fM1XgpmfyArcIrKC+uVZ32+Sn4t9Jyqo8hAOu+TXfHOFQRh1rmILuCpUlZ7Yo5sggIQPSKhRZskO0Avr+QXdcYa5YDnU1gT8IIRk4lINu0cGRw+B7EUw13bISzOGucpIcq0inJeToQXRHSInwuNDNCTOO4tmEY8zhXi7uinWyfGV+HySS9vID13rim5CjEUZMvLSI5nIoOwx3M8JXXe0YVC7RGsIaNiEGcNz0gC/ZtDZW8udHk2sLYiZ6XpGukVzCABfFc5YibSABFATsF0iFKeXte+7/8uvlbT4unLCP4XiRENIzkLITPaI44MiCPxuOyFu3kF7bnzIvAunWdDkIyXZeM5QzRhDlVg0oYLIMJgt8FWSx1jKFHsFT3xzSLwh4SRjFoZ9vGubPImZ39wnv5Xr3zGLGOYrpNxUSk4cDuRk5BUWOOyCRnKCWwuNkpwbi6kHUCsDKJokHnuGOf0QqB3FDOO4qsBB1wxk0PzyzulPBo1+oPEn2qswp9tPVg5JoneIMNC3xX3l1HZ3fZ/89NNPCL2q1gefJt0QkaDC11OaqZJycpYLHnRCSOioLtFsTyfqfzHuIg+EmXSevESFTeX6Zqwm6HLC4qdJvDzBXqUOiQ6WnZ/+XB7vey/Wx2Oc2nhB/+ZI7qEN4XJitsaEKMYMFwfqiC9fQPqPPAkVKHa3vJGHMe5WwB0EPUEfpiSS03u9CAym5FPf/L7/WG6Tl8UtTFQa6L9xVs5QbEDyLdRjrF8AyvJ8YKoCWXWor+0oEZgQPjWjFl4iNS56WjFdiY90aZJ7REiMMhEBbC68KT7RCK22aTte0da7coOjlLRTgC7uiB+92gw6/EC+uOCNVbzKcMFXnAuhxyxmdKkxEeeXYesAjzU+D9uxOLbg36/XK6IpARMnhZMys0h5+RYoxRT7j8kATqcaklPHKNx2LeOe+IGADtXvxQzOys4C0rWm+O/KEiAVUTfGrU0uAiouZNM1378JwZST2J4Hazx1UtZNvrWZOQxVI1A64QbJL45Y+YiQc+rTJ5fUWs/nq3V5VeQHCLYwbZ+tyD06QF+aXmEeGK/pPWWg5ZIYJCgnncUBoF1PqrCOmOOm/a9hLwHRDJHLqP5ywr+35Xa1/zP5Lf+4AYy9yQtsU2mgvFIvoNsmrlxi3i6N6nwhx4k7HWupJ067/RikPUJwIfFSMigYEl9iDHrIk1fF778XW+y26hRF8yTzMs3MzEbJDzowjHvi6lGzlJnyAz1JvitFZJiiz3MO766Tt6tNuQeBdvW5hWqUJQBu471YLtBHq0B+i4wUV/ajw+QYAnkKh7Ccab+lRySV4O9ihzCSk6cmv8x9mKtL3pXb/TrfXCXvt/lqnTxf538WkPb+stiskmefrlb/AZJ5HfjaZsgpvFFluJtT/x8f8v8RI0ExzQ2HlOE4qD29nWjgl1vAsT2yoYkgueX2twdnxiNLcFAG24Z0obR3y2mJdjjFgKTaShZd4XHp0wxYHQpS9jjtcEg115j23tF0T3whNWG8x3JBD7f5sfov8lsiMaDkY4NnuUPoxIiQbZofOeTqLikZgsoo/gUMXGOegY6FvcNyFgiSmYjhjnHTeraAdsBwIVHKomAVQ8pPhlx4ThrSuYmQosRM9M8ycQVRcmzf0Oq+kYw14InwxJWDTLONDn1YmYai6V3MLy3QniORLRT9C0w2zYeaLqod6zBRDy26wybfBQYnQkeC0yLW2MT8WbKKk7HHgKuqwVWjifLbnmjw2DjbTUyEvbgsy31tj01bOVnzBdqVTpAzi/u8SgNorpkPkiJmobl5GrJUu5ZOikl26MGIGjsKPuMgqR7mMOAoW7JcWAj4MjjswFGsxEubApudxbX+L8tN+SnfVJzzzcecpw5KS9REpI0nmQdSzkIO+mY8gTzliDEmGgB0q8XCWe1BSiDQarImsAhmnYdTr2zEHo9T2aCMLONgYTYIpEtiBUDSyEiPpFCJJ7D8YuxcW5MuJLLeV1f3yYvVblfelJhRZLuaW4RRyQ19EZN0DAohoTCeZRRxqBzVIdk4mK3zfDBmSrFJa2RCnNt+qeUw21EQCoOcxwpYIIuqSoB+fWKyRSjpSHZcgu2I5rBEL634cNNypM3Mkx0ECI9P4M9jBz22PKGjibNc0o9XuOTHcr26yu8x7cB0FBWHen+iAJZZCDCaOsBGcSBy0JTi3VrG4FRjeLfmR2lBCSUJFrOSw5Qkwl2WIyhoZCbPhQdCEEYSMVSzoY7Xzz64o7TDX8sPxXYP4l9CUxE17tbMszXJrZFn8/0wITvjLBR5oGLuedm06xhnxiL1JHD9jSRcCOzNVXDBPAakGeWQ2KoRyv2ewOiqy7cg/nl6kSIrDjuPQtEzNsweuXd3qzqbOQcbxVYf1ixoEmHy1fjn1YaTsoFY5dNQFZSbBJ+rr8+9B4acafpgJPjZPLe2lQvPphIEEi5K3WR3SSX2K0gqSTFIbqJWbGZ9Bdtl/DzTLX3W8v53vvmY/JhvduBCXt84GuNLMh0Ry5Y2aHLw4NLVLJtE0GyowfH1XNfLqLlOyiJg0yGY/CTRZVl+gpihI/KL6IjeXa/W+VWxvrte5YmzOGh5f78tdkVSJd/cY1SF6NQF0hJ1KdUS4fjXIl/a4IRAuDBhumf2QbREaYCqKALZ8Jbxjx236lAR9JU4d3nD46aFpj+ljx1ZHlEgeUyJ4mEmkDOvDHnRBpy7PNIlLAKwBtPWJb5wHl44M63T+8er5Purj8VlefuhwDGLh1ADTVJKcEehwWtyspeuY6AWeUKBexzywzyXGoSmLAjBSei4+IDNaV53FXP9UIMuD4go4+jInEjim1deo929JzY5KhRlJszT3OQqSCb/tCoPu2OHsL76XKzX374rUVZkcMhGhGQiWwSm0bz0jsM0atgARE7za8N8YZzd+pmsRhUZtRgOuzsE42wAjPNfrmN4Uzyv4gpf5beNU+cp4l7Xu0mUFhpvdhkxvycG0OlE3zYSVAO7vIGSK9kzPSbCIrTwwg0aJaMKq94tfIlbHS53ss9jErkN6ZNEAMr2EWcnz/Z5ZNIIMlnNgrJRxG4cLnnr4okHKqIwkty8TRGHkM3vxXZTFJUlfrnZoeAk69Y6lSLgES/tbO+20PluMKIbHfUk04wKWO5+IsO1O96VnydDHzbyOU3+GnASEZIEDqtQktcXIE8V6+T72w+r1RVf63VTILuxKmzuGVEJm1AKi/Qh+oyO2aebYDbMIGJnuU0jaoywYgp1o47pT9ClUUsuDyemf5JPUxwH7TKuKsMED8fMWCXZ5zPc5zN8ig63TGODE3UL9bdQf8WfbVw5Wt6uNqvLm8psYl1+7u6ItaFgc0kkYWTEEEgtcUtUEwCAkAGvAJhWZMtPX/DAdoGcpVhWOjb6ZKmLUEzVhHb48RasxW3yvNzkGCpuuqNcoX5QnQ2I1xCLoFFulHLdPrKiDDPOz6YVmLPciMTbcO6UH8yj9UQlGg3AmK8ni/qtvizyTfLb8b7eVVdgwrQkY/JFqmuYyI44eo1A4DHyEX35fOA+Fogb5oyIAJGWZ1Gh8FuOUZNJw3ozTcyz5Zw25/Ez8g/5dnWs8foGxix1G9YExhN+q0gXnbMorsQTEfNF0P9ikQP6XxkLsemZwi3BZOdzFsn1KFkg28R8wQofdvvVJvn+6nO+vdqBbZsMiELFousYJy3+4QoLlBvNnKPNROLHeLbhTEHwcJOMg7VfEIl/U63f48W6wlVL6sZj0EFVkvTARa3bxBRflvn5NZ3cSE6MGuMfMyJXEMPURnVGY6+aiJ5f3pTJ3/P1GlRGqvNOFch2OF/ICZrymYmlTectXs1p5ydRpaMHaerMKXK/5vfHDuvXw12xRZ1R2krI0qfqn9WkEWnXP6svMyIdMwIXDBwb5DXNvVUuqzG6yC+3eZX2WSavV5uPoC469l6HXfLs8vD772Tv1ikIjFxYdEAu957kyiP3XOGNQJhYbAnaXqDvGLDPFeJilluxYCtmx3ipeVjtFBAFdM3i9Iw0dDYSbOAit2bNr14SE2tMEA/FpiwjXDYcgVgce2m0PhcuApNIG79e/eXZ5mpbJD8eNshyUjU2In3ro4ezL6I5IdR5tGcRD+Yx9EBR7wNxRbKXKUOkBwbRErgoaR27SwciDlwvDmlQktp/lO5BtgsVxwaCf0mv5khmjQkpjCRyGLORESajFEYvy9t8s893yUX+geRJqtrbpLHxoMk1zoR0RspONdoKSThGmN4LZKCTmAOUHOBC9Zj27DDdyrCYA4v53nCMiFjeM1o5yEjZBZefwV5HhGUZjhKyNISJWiIsI5nZiInKQOCzI5Z+w5jou21xWU88n11erw6fc8yuycA1UyCmoojjln+EEz7UfYpHj8Xhhw3owmxo7qWZ9gC3EjOJvUpkginnNgC6hpcPzoDIsOYD6wbFuG7yjJvcHYdX+j/zy+vkTf6P1aZAMz3Z2UDQSPcsGOmuRUgThaeRCGzsgoeRSX6qS9jYhWNJ39o94G7K5l3d9cylPI1Mjeris8iJ7pjWJPBSeBx7eFziDkdeNg3pipAQJBYwWTtu7Idi3Rik4sQDtOImhJfKR/AYAiFOGQ1xGrys6VmDzRTm2XKibcCIE5z4EFkef2DAu0fFfAOe3iA//2N1WyTHS9smP1yd1FikjSkq3thCmd/zoZYsRNUfHHlAkiy06ApnkHGNKPe/VXIa2uIfR0wHVX3PRw+3w+zpuekfiuS4cV8S5Vj9UBv7D7KS/SKMJKDweG6e4EdAptlEhoJjB7SfhJlmY3RjYtgIgnhwnQV1eZuvVzfJ23JzgxZrsht5GLxxSxGIqpmu9/URg6bstEUyyM3F8qpJ5ZVob6u5S2IW5EBPCZwCYtKwlaLHFSyJuW1AOySWpzA3ztXF/3yuUPF1+fkKOOr1x+ogcfM0w0ttWC8jR3hwuZnCz5lDj2yMO9Owjps4ncpzrN+X9+u81pbUzFEKijejaZJj4s4IinfzDuV5XquLziwlm1lOm3goOajsIxqU4amWJDSir0iCkC0iQfjxeAnfHzeHX8vLGwwzeV18Wm2Slwfq/lLnl7T6A4FeP0NZJuIBrloacX9xqLf3Act7wGF7xIFTREUEiEsZc7xXwHvIEOjN+CsqYoY/epi0Qhht6bBPukrD7i8UlyF4JpEUk1sbXtt05Joe9b1/dltskvfX5e0d6tRUw0lN+wisx3bPElRBBTpTNcpYF+n86CetI6gMaIoz7sulVcjeS7LIUYc26+KBIMvhlk5yd10eOcq/ShJ3TspPDDr+KBmAYENIXPh6EYsqvCu2x6pfFJuPhw1aPWUd6i4FOgdkKDrIgkHnKgsY1mQ0I3UwsRDBSjNYdA/XdTRjy2ChW1zoBvsEoBdZXOrQaGYAxjlAZzThSXFc09igK2G/u5XD+gNlCc+JLnaUbGXkMWJX6GzI1E0iMzVjHZhxQeFgj/B0cbvaX1PlcQ26t0teEuMI4vakQwzLcTMXIjjyAQlCyj39+MwFbd1Itgkx48OpiziFetBSDA2lHuokHFMWCMudBIDMJdhpIBCbg8tARi4DiGRLE4BikdctR0GxwsQZFMeSf5+3O3xfe2JAaSbwWuAISIcvrJosNNOMDKolr3tgr5cMgTdZQBooUnbAEzu/SYKjEKSIYKsQPMUDtnqt+jaOIsPz3WPdNfHoNY+gr0LdH7joby8Pu+Niz4Fe0YaJmx4JnQacyEdEX0hG5kcSK4rLsJ8TPKJMTXJ1U8CzwCEbelGYUflFqJPQEQA+Y4NDiWNCHZCckF3SLXDjj1b679viKvlHvvnHuij2aOrlOlSHppO5kLQom7yyu/PcZ9wKiOy3AOwoFjONe/EoSo3GhFokUDg4znVIt8D5EzqmPO9eXy+4LBaGRcJguckgXekQE8FODicbR5wqjvW+uC7u7nJMjc9qGaHvIfE6hOKpySu763N8ykNtpBm+qaGQjBsRjMPx2OSOZt7OtGvEUttA8APu9RIJckrG+58nWtkX++LTsVl/dpXf7gDIsx0WT1q18/EfFRzW6AWAl/G4xsQwq6e5WWSjxi2W89MDgSdfkJ7+vPxYBZ40/1N+Wl2C1xNEDUpyA1/Ebp2rKBGQd4PR8WgWM5XA3BEipDtVl4+Fa/2Y5Gk5WGLCX3bnGJtWRqv75EV+V6zzEwZza6afLQvFzwNrHVOJER2gihrGKJ5aNGkJ44ksbISgnjLJrzyd2p5yXb+g3venXb6qkgS3+effSziO6+6LuT0tbAkkQxj2IJXZ9jUmIy2BuhZbzKMymzH6A/dgW3YOQ6AGMin+clEpAd/ne+Ay1aQH3/N7Ot8RjJuznbg5d12Wejqauvtqjbyebw+XRQV/bzd7jAysF67tTdLMotKhcDrIYHHFzJM3fZwGwYxw8rJjjLzOUtz/fcivVtvkRVkdvJtuW66Xq+jpS865cNOvz2JxzNecd+G+OqxXeSP7W6/udlBb9VS1FXHXycWrm563uuqs1f1ld5lvk/e761Xx4XMBxRXYM6df08pVinOG9ajqirkJVNkYj0X74Nl8Dvdbrg57U+6SZ5uPxbrYJW/yGzRFfNZot38t8k/FDq3xRIdqSovwB2UlnMSpIIhtVUjfInBYKfrxa9ToHI0RtQ8Es6tTY+ETQwZpAlcpHbBGBMcNxR2zyNRLUUhlUO2rhjNKkL5ATBlSnFbKB40RcVzpVMgYUZEMqgxeEzGRndD4MiSvi91ujQKxJqyiG1n5QAaVNIEZhnxCmagg2d0knQTIJBn6aLQvpGj9CfukRdEz3Yxn05AXVXLNg5ZcXOI55gMKMYNjakLsIfQETVYQ0hNEOlIiZglHIta3FZtq2f+wXd3ishcoJYCo8RSeV9/tC7F4FLrIgNBFnhbgxBbRCu6Eivi2j+R5Y7KBjY6uuuXuAD83+gH5yRxVIAIsUjDshAiFrQuZDFJVoAhMM2RUHDbSheWmOO78v+afVjnGT2XdInfYzEkXGGY8IvU55VElMWGBZW5Z0gWG0joSPmUNpyLIURlzjqfNKGZ562TAHw1mMZqMM0Rgi3QLHPxR59N/rvLVtoAMi67YKaa4e0S7Fcr+xXwTRLS/xNGV8nSqd5LhexI1BpanLl4qJjEAVEVPkxjIMfEGAcoRT7Cg3mg+MOZ9+iDofL/a7Sp05f7DYQ1x7o1Hn2oziKB9k9kiojDBSGZkqqeY2KA3bNTQGNKZtBoX6D4RHHWMGMNznkn4GA7ZoWHTyJFDd1tzDgD8zeEmT16Wm8tmfHVCMBK1i3lDOGn+HO/XT7pMPHoM4UZhjKRSTNRPLugZ7IAs6NE0tL5eoqBz3NNaIjdQCOZ8qUIut6QD9NAJGHeiGu7jgSLCWM9YRKZJGSthyOaWPs/uz4r8vUKb8+qJthwObYD3aFrOSJ8+r0JWYTDzKo8bfEUx/YPgqhb55BlOvWwaoh7J+SqygEOoH5xqCiAeiak6I8FYZtLGKQ6DY2k1LCQzfLCpkHeEJi8uJBV88k3+It9cbcvkbX57uCnW+e7602q9wiwyCBU06NMkkFJqZpc76H2QMTqx7rNRSKSg4S1cXOjd1VuraXNOzdjuOmKXqAdlRxlZ4CIUwPnkXJRnV+XheJ6vim1JNWXC9Awx9aKQq581yBYyTgIcNEq0885xtNwJTbEN45IHEqnOC7q+yrctifCq2H5YrffARBGda0OKYMv5cFeMEiSqHTsmegRrLOfmFsXcMA3jvuKbYHrOU+ew5arP5byKeE5elOUd4Gk1UaGNLnJfA64OjrZq4tAErOcVB9EWm2bHtPu4Q59pnF1uNveYMlEPs4+vZfYkizcul/5aZtni4cSpcfX3Z96dqzy5H/PtFUS91h626ZOmyaFrknjS2j42cyx9HMMoPfO6fV18Om7Kb8pyA+Ff9VbsmuKKr2FT7gASwcUV5mueZJ+Pp9BXcv+//w/hcpdg')))
def v2panel(db,store,day,rows,saved,events,err,scores):
 run,games,results,a,b,gaps,v21=v2build(db,day,rows,store)
 store.execute('create table if not exists nba_forecast21(uid text,day text,start text,created text,prob real,baseline real,stamp text,both integer,reports text,primary key(uid,stamp))')
 assert len(results)==len(scores)
 store.execute('create table if not exists shadow2(uid text primary key,day text,created text,prob real,detail text)')
 store.execute('create table if not exists roster2(uid text,stamp text,created text,detail text,primary key(uid,stamp))')
 out=''
 info='<p>The latest saved forecast takes priority. V2.1 uses rotations, V2 uses team statistics and V1 uses game results. All probabilities are experimental.</p>'
 if isinstance(v21,str):out+='<p>V2.1 paused · '+e(v21)+' · Refresh to retry.</p>'
 else:
  live21,recent21,recent2,covered=v21
  info+=f'<p>NBA archive · 7,087 box score pairs · 7,080 games with reports at least 15 minutes before scheduled tipoff. {covered} of {len(recent21)} comparison games have reports. Historical data via <a href="https://github.com/llimllib/nba_data">nba_data</a> and SportsDataverse. Live ESPN statuses can differ from the final official pregame report.</p>'
 now=lambda:datetime.datetime.now(datetime.timezone.utc)
 data={};stamp='Unavailable'
 def ready(uid,start,h,o):
  ev=events.get(uid)
  return not locked96(store,103,uid) and day==str(today83()) and ev and not err and ev['date']==start and nba_pair(ev)==(h,o) and ev['status']['type']['state']=='pre' and now()<datetime.datetime.fromisoformat(start.replace('Z','+00:00')) and min(len(games[h]),len(games[o]))>=5
 if any(ready(*r[:4]) for r in saved):
  out+='<small>Pregame checks every three minutes while visible</small>'
  try:data,stamp=v2injuries()
  except Exception:out+='<p>Injury feed unavailable or stale. Check the last saved timestamp.</p>'
 ready.model=v21
 lines=current83(day) if any(ready(*r[:4]) for r in saved) else {}
 feed,feedstamp=data,stamp
 alerts=out;out=info+audit84()
 store.execute('create table if not exists props80(uid text,stamp text,payload text,primary key(uid,stamp))')
 for uid,start,h,o,v1,x,y in saved:
  data={};stamp='Unavailable'
  if ready(uid,start,h,o):
   result=run(h,o);p=result[0]
   pair=lines.get((abbr83.get(h.split()[-1]),abbr83.get(o.split()[-1])),[{},{}])
   data=hybrid83(feed,pair,games,h,o)
   stamp=feedstamp
   if any(z.get('confirmed') for z in pair):stamp=now().isoformat(timespec='seconds')
   if stamp=='Unavailable':stamp=now().isoformat(timespec='seconds')
   previous=store.execute('select info,stamp from card83 where uid=? order by stamp desc limit 1',(uid,)).fetchone()
   if previous:
    prev=json.loads(previous[0])
    for index,z in enumerate(pair):
     if prev['lines'][index].get('confirmed') and not z.get('confirmed'):pair[index]=prev['lines'][index]
    if prev['both'] and not all(t in data for t in (h,o)):
     data=hybrid83({**prev['reports'],**feed},pair,games,h,o)
    else:data=hybrid83(feed,pair,games,h,o)
    if any(z.get('confirmed') for z in pair):stamp=now().isoformat(timespec='seconds')
   record83(store,uid,start,h,o,day,p,games,lines,feed,feedstamp,ready,db)
   newest=store.execute('select stamp from card83 where uid=? order by stamp desc limit 1',(uid,)).fetchone()
   if previous and newest and store.execute("select 1 from trial85 where uid=? and instr(body,'test87')>0",(uid,)).fetchone() and previous[1]==newest[0] and store.execute('select 1 from props80 where uid=?',(uid,)).fetchone() and store.execute('select 1 from shadow2 where uid=?',(uid,)).fetchone():continue
   if not isinstance(v21,str):save78(store,uid,start,h,o,day,p,data,stamp,live21,ready)
   detail=v2detail(h,o,games,result,data,stamp,uid)
   with store:
    if ready(uid,start,h,o):
     store.execute('insert or ignore into shadow2 values(?,?,?,?,?)',(uid,day,now().isoformat(),p,detail))
     if data and store.execute('select prob from shadow2 where uid=?',(uid,)).fetchone()[0]==p:
      store.execute('insert or ignore into roster2 values(?,?,?,?)',(uid,stamp,now().isoformat(),detail))
  if ready(uid,start,h,o) and day==str(today83()) and (retry96(store,103,uid,start) or data or not store.execute("select 1 from props80 where uid=?",(uid,)).fetchone()):
   allowed={t:([mean(v) for v in zip(*(r[8] for r in games[t][-15:]))] or [112,13,44,25,5,8,181,1,.1]) for t in (o,h)}
   created=now().isoformat()
   payload=['Model 3 · '+created+' · Injury feed '+feedstamp+(' · Saved availability used' if previous and prev['both'] and not all(t in feed for t in (h,o)) else ''),[[t,prop79(games[t],data.get(t,{}),allowed[o if t==h else h],t==h,pair[0 if t==h else 1]),t in data] for t in (o,h)]]
   with store:
    if ready(uid,start,h,o):store.execute('insert or ignore into props80 values(?,?,?)',(uid,created,json.dumps(payload)))
   if ready(uid,start,h,o):
    try:freeze85(store,uid,start,h,o,day,payload)
    except Exception:
     if not retry96(store,103,uid,start):raise
   if retry96(store,103,uid,start) and ready(uid,start,h,o) and not monitor.pause.is_set() and not off83.exists():
    recent=store.execute('select stamp,info from card83 where uid=? order by stamp desc limit 1',(uid,)).fetchone()
    if recent and parse83(recent[0])>=parse83(start)-datetime.timedelta(minutes=5) and store.execute('select 1 from props80 where uid=? and stamp=?',(uid,created)).fetchone():
     note=('Injury feed unavailable · saved information may be used' if feedstamp=='Unavailable' else 'Injury feed '+feedstamp+' · '+str(sum(t in feed for t in (h,o)))+'/2 team entries')+' · '+str(sum(bool(z.get('confirmed')) for z in pair))+'/2 confirmed lineups'
     with store:
      if utc83()<parse83(start):
       if store.execute('insert or ignore into final96 values(103,?,?,?,null,null)',(uid,utc83().isoformat(),note)).rowcount:capture97(store,103,uid,start,day,h,o,payload)
 pairs=list(store.execute('select p.prob,s.prob,p.hs>p.vs from picks p join shadow2 s on s.uid=p.uid and p.day=s.day where p.hs is not null and p.vs is not null'))
 def metrics(label,sub):
  return [label,len(sub),f'{mean((p>=.5)==y for p,y,*_ in sub):.2%}',f'{mean((p-y)**2 for p,y,*_ in sub):.4f}',f'{-mean(math.log(max(1e-12,p if y else 1-p)) for p,y,*_ in sub):.4f}']
 report=[metrics('Historical V1',scores),metrics('Historical V2',results)]
 if not isinstance(v21,str) and recent21:
  report.extend([metrics('Comparison V2',recent2),metrics('Comparison V2.1',recent21)])
  out+='<p>Comparison window · July 2025 through Dec 28, 2026 or the last available prior game. Used for model comparison. V2.1 adjustments tuned on 2024–25. Results on future games may differ.</p>'
  group=[]
  for lo,hi in [(.5,.6),(.6,.7),(.7,.8),(.8,.9),(.9,1.01)]:
   sample=[(max(p,1-p),(p>=.5)==y) for p,y,d in recent21 if lo<=max(p,1-p)<hi]
   if sample:group.append([f'{lo:.0%}–{min(hi,1):.0%}',len(sample),f'{mean(p for p,y in sample):.1%}',f'{mean(y for p,y in sample):.1%}'])
  out+='<details><summary>V2.1 confidence and actual results</summary>'+table(['Favorite','Games','Forecast','Won'],group)+'</details>'
 matched=list(store.execute('select p.prob,s.prob,f.prob,p.hs>p.vs from picks p join shadow2 s on p.uid=s.uid join nba_forecast21 f on f.uid=p.uid and f.day=p.day and f.start=p.start where p.hs is not null and p.vs is not null and f.created=(select max(created) from nba_forecast21 where uid=p.uid)'))
 if matched:
  for j,label in enumerate(['V1','V2','V2.1 latest']):report.append(metrics('Live paired '+label,[(r[j],r[3]) for r in matched]))
 if pairs:
  for j in (0,1):report.append(metrics('Saved V'+str(j+1),[(r[j],r[2]) for r in pairs]))
 out+='<h3>Same-game comparison</h3>'+table(['Model','Games','Accuracy','Brier ↓','Log loss ↓'],report)
 out+=f'<p>{len(pairs)} paired finals recorded across opened dates. V2 trained through June 2023, calibrated through June 2024. Log-odds multipliers · logistic {a:.1f}, boosted splits {b:.1f}. Zero means excluded. {gaps} team box scores skipped for incomplete inputs.</p>'
 bins=[]
 for lo,hi in ((.5,.55),(.55,.6),(.6,.7),(.7,.8),(.8,1.01)):
  group=[(max(p,1-p),(p>=.5)==y) for p,y,d in results if lo<=max(p,1-p)<hi]
  if group:bins.append([f'{lo:.0%}–{min(1,hi):.0%}',len(group),f'{mean(p for p,y in group):.1%}',f'{mean(y for p,y in group):.1%}'])
 return alerts,out+'<details><summary>Historical V2 calibration</summary>'+table(['Favorite','Games','Predicted','Won'],bins)+'</details>'

labcontrols="""<div class="chooser"><input type="search" id="labQuery" aria-label="Find team or player" placeholder="Find a team or player"><select aria-label="Game status" id="labState"><option value="">All games</option><option value="pre">Upcoming</option><option value="in">Live</option><option value="post">Final</option></select><button id="labReset">Clear</button></div>
<script>
document.addEventListener('DOMContentLoaded',()=>{
 const query=document.querySelector('#labQuery'), state=document.querySelector('#labState');
 const clean=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
 function filter(){
  let count=0;
  const q=clean(query.value);
  document.querySelectorAll('#lab .game').forEach(g=>{
   const team=clean(g.dataset.team).includes(q),roster=g.querySelector('.roster');
   g.hidden=!!((state.value&&state.value!==g.dataset.state)||(!team&&!clean(g.dataset.players).includes(q)));
   if(!g.hidden)count++;
   if(roster){
    if(!g.hidden&&!team){roster.open=true;roster.dataset.auto='1'}
    else if(roster.dataset.auto){roster.open=false;delete roster.dataset.auto}
    roster.querySelectorAll('.player').forEach(el=>el.hidden=!team&&!clean(el.dataset.name).includes(q));
   }
  });
  const empty=document.querySelector('#noGames');if(empty)empty.hidden=!!count;
 }
 query.oninput=state.onchange=filter;
 document.querySelector('#labReset').onclick=()=>{query.value=state.value='';filter()};
 filter();
 setInterval(async()=>{
  const cur=document.querySelector('#v2panel');
  if(document.hidden||!cur||!cur.querySelector('.game:not([data-state="post"])'))return;
  try{
   const response=await fetch(location.href,{cache:'no-store'});
   if(!response.ok)return;
   const next=new DOMParser().parseFromString(await response.text(),'text/html').querySelector('#v2panel');
   if(!next||!next.querySelector('.game'))return;
   const key=d=>d.dataset.name||d.querySelector('summary').textContent;
   next.querySelectorAll('.game').forEach(game=>{
    const old=document.getElementById(game.id);if(!old)return;
    const a=old.querySelector('.market96'),b=game.querySelector('.market96');
    if(a&&b){b.value=a.value;choose96(b)}
    const finder=game.querySelector('.find100');if(finder)finder.value=old.querySelector('.find100')?.value||'';
    const keys=new Set([...old.querySelectorAll('details[open]')].map(key));
    game.querySelectorAll('details').forEach(d=>d.open=keys.has(key(d)));
   });
   cur.replaceWith(next);filter();next.querySelectorAll('.find100').forEach(i=>{if(i.value)i.dispatchEvent(new Event('input',{bubbles:true}))});
  }catch(err){}
 },60000);
});
</script>"""

from zoneinfo import ZoneInfo
from pathlib import Path
import urllib.request
east83=ZoneInfo('America/New_York')
def today83():return datetime.datetime.now(east83).date()
def utc83():return datetime.datetime.now(datetime.timezone.utc)
def parse83(t):return datetime.datetime.fromisoformat(t.replace('Z','+00:00'))
# One prospective candidate per game. Keep its inputs and paired scores separate from production.
def data85(url):
 import email.utils
 with urllib.request.urlopen(url,timeout=5) as f:
  data=json.loads(f.read(8000000))
  if f.headers.get('Last-Modified'):data['_updated']=email.utils.parsedate_to_datetime(f.headers['Last-Modified']).isoformat()
  return data
def match85(gid):
 if not re.fullmatch('[0-9]{10}',gid):raise ValueError('NBA ID unavailable')
 b=data85('https://stats.nba.com/stats/boxscorematchupsv3?GameID='+gid)
 root=next(v for v in b.values() if isinstance(v,dict) and 'homeTeam' in v)
 if str(root['gameId'])!=gid:raise ValueError('Matchup game mismatch')
 rows=[]
 for side in ('homeTeam','awayTeam'):
  for p in root[side]['players']:
   for m in p['matchups']:
    s=m['statistics']
    names=[norm78(z['firstName']+' '+z['familyName']) for z in (p,m)]
    n=float(s['partialPossessions']);pts=float(s['playerPoints'])
    if n>0 and pts>=0:rows.append(names+[n,pts])
 if not rows:raise ValueError('No defensive matchups')
 return rows
def features85(c,d,h,o,lines):
 # Shrink small samples of games started together toward neutral.
 units=[];defense=collections.defaultdict(lambda:[0,0])
 for team,line in zip((h,o),lines):
  five={norm78(n) for n in line.get('starters',[])}
  margins=[]
  if len(five)==5:
   for body,home in c.execute('select f.body,p.home from finals83 f join picks p using(uid) where f.day<? and (home=? or away=?) order by f.day desc limit 60',(d,team,team)):
    b=json.loads(body);starters={k for k,v in b['teams'][team].items() if v[3]}
    if starters==five:margins.append((b['score'][0]-b['score'][1])*(1 if home==team else -1))
  units.append([len(margins),sum(margins)/(12+len(margins))])
 for body, in c.execute("select body from defense85 where day<? and body is not null order by day desc limit 1200",(d,)):
  for a,b,n,v in json.loads(body):
   defense[a,b][0]+=n;defense[a,b][1]+=v
 return units,defense
weights87={"Winner": [[-0.09484436727438333, 0.7756457416029329, 0.03294096045366916, 0.11957357028295786, 0.24506518407086733, 0.0], 482, 0.21813399533009387, 0.2174365663900415, 0.0005757017463159298], "Margin": [[-0.6722053348090429, 0.9085432222795965], 404, 11.400495049504949, 11.203465346534653, 0.054947561449916485], "Total": [[-26.31060469329944, 1.110393499581482], 404, 14.529455445544553, 14.539851485148516, 0.06786567803363415], "PTS": [[-0.008641918828271757, 0.8760441798614506, -0.07765394197968166, 0.24991805292017738, 0.15951544163006542, -0.0666113979627641], 404, 0.06673927624428282, 0.06678449606549774, 4.645036920058024e-05], "3PM": [[-0.03913109275413313, 0.9241435387525289, -0.2005461873716899, 0.1557941857819599, 0.11941231692334012, -0.14298766394611997], 404, 0.11638586622925705, 0.11641610767515088, 4.3920783278260035e-05], "REB": [[-0.055484524344823094, 0.9316913483923392, -0.07881293872211981, 0.2032664893998167, 0.09631613531297131, 0.06571198022528699], 404, 0.09577197829128556, 0.09578429835434162, 1.5259331774604623e-05], "AST": [[-0.03023747154125419, 0.8745136849020255, -0.07194693566621678, 0.24848470222348032, 0.12818895409770936, -0.23817070950755004], 404, 0.08386986565835504, 0.0838184076454776, 7.606332735413321e-05], "BLK": [[-0.00965810790563056, 0.9642648076843723, -0.0832412540247643, 0.10847492050980598, -0.028362853221293036, 0.12399576567038174], 404, 0.09756889479757402, 0.09758906510726427, 1.804160957497071e-05], "STL": [[-0.010174769745235145, 1.007046023568971, -0.026444909070427992, -0.008825203591727424, 0.012494386304621736, -0.015538472121909893], 404, 0.14228253899775564, 0.14228544967226006, 1.0978333528813014e-05], "PRA": [[0.01871771061635419, 0.8831754656149167, -0.07113961601971679, 0.26767282067860093, 0.1262314181139836, -0.060719514345805914], 404, 0.0733171598180735, 0.07335193031988997, 6.830271612777707e-05], "DD": [[-0.17324362693875128, 0.7900425541596403, 0.008663846808040042, 0.2622700955741036, 0.14737458768472583, -0.011023163072262676], 404, 0.0553894601789629, 0.05555292696339023, 0.0001060565148411471], "TD": [[-0.09133678452533643, 0.5878303906065409, 0.0, 0.5900432142739663, -0.009336883986762714, -0.0023118520969703064], 404, 0.0036905688919641366, 0.003706088367224643, 1.4866591857639626e-05], "PR": [[0.02854609434905117, 0.8656858652989259, -0.06333099545003608, 0.27185571118209184, 0.14574155691915056, -0.0775348558940455], 404, 0.08089571297981404, 0.08095268388301431, 7.583153280963085e-05], "PA": [[0.001558219114643721, 0.8160804787740589, -0.025329645778782238, 0.3357552087630528, 0.18091196915849378, -0.07626673877909004], 404, 0.06713844711999925, 0.06725593426926141, 8.468504820193861e-05], "RA": [[-0.0332623038634106, 0.8898077877374263, -0.102213620667497, 0.24448911422808836, 0.13311989323454163, -0.0748866844149105], 404, 0.11244175156612193, 0.11245733462407423, 7.43828680861926e-05], "STL+BLK": [[-0.02901567653022121, 0.9573317747054293, -0.20003444019407352, 0.09548744938157845, 0.09916540506814046, 0.10768403653162809], 404, 0.1448416230940084, 0.1448395396960575, 1.9924628078862486e-05], "TO": [[-0.021181651014734217, 0.9281229871110885, -0.11829244150232737, 0.1227900007153233, 0.14942721274771756, -0.02215299267284704], 404, 0.11490847306384518, 0.11490972485788331, 1.6798115716524552e-05]}
def calibrate87(k,p,t=0):
 w=weights87[k][0]
 if k in ('Margin','Total'):return round(w[0]+p*w[1],1)
 z=math.log((p+.002)/(1.002-p))
 return round(sigmoid(w[0]+sum(a*b for a,b in zip(w[1:],[z,max(0,z-1),min(0,z+1),max(0,z),t/10]))),3)
def candidate87(r):
 out={k:calibrate87(k,r[k][0]) for k in ('Margin','Total')}
 out['Winner']=calibrate87('Winner',r['winner'][1]);out['props']=[]
 prior=None
 for team,name,k,t,key,p,q in r['props']:
  if prior!=(team,name,k):ceiling=1
  prior=team,name,k
  ceiling=min(ceiling,calibrate87(stats83[k],p,t))
  out['props'].append(ceiling)
 return out
def grade87(r,f):
 model=r['test87'];x,y=f['score']
 scores=collections.defaultdict(list)
 scores['Winner'].append([(p-int(x>y))**2 for p in (r['winner'][1],model['Winner'])])
 for k,v in [('Margin',x-y),('Total',x+y)]:
  scores[k].append([abs(p-v) for p in (r[k][0],model[k])])
 for (team,name,k,t,key,p,_),q in zip(r['props'],model['props']):
  z=f['teams'].get(team,{}).get(name)
  if z:scores[stats83[k]].append([(v-int(z[1][k]>=t))**2 for v in (p,q)])
 return {k:[mean(v) for v in zip(*s)] for k,s in scores.items()}
def review87(c):
 groups=collections.defaultdict(list)
 for day,result in c.execute('select day,result from trial85 where result is not null order by day'):
  v=json.loads(result)
  if len(v)>2:
   for k,(a,b) in v[2].items():groups[k].append((day,a,b))
 rows=[]
 for k,(_,n,a,b,se) in weights87.items():
  sample=groups[k];dates=collections.Counter();status='Collecting'
  if sample:
   delta=mean(y-x for d,x,y in sample)
   for d,x,y in sample:dates[d]+=y-x-delta
   error=math.sqrt(sum(v*v for v in dates.values()))/len(sample)
   if len(sample)>=200 and len(dates)>=30:
    status='Review gain' if delta+3.5*error<0 else 'Keep current'
  rows.append([k,n,f'{a:.5f}',f'{b:.5f}',len(sample),f'{delta:+.5f}' if sample else '—',status])
 return '<details><summary>Calibration check · '+str(len(groups['Winner']))+' new finals</summary><p>Fitted on 2025–26, evaluated on 2026–27 through Dec 28. These dates were used in earlier research. Lower is better. Margin and total use mean absolute error. Other markets use Brier. New finals compare a fixed calibration model with the current forecast, separately from the adaptive trial. Negative changes favor calibration.</p>'+table(['Market','Replay games','Current','Calibrated','New games','New change','Decision'],rows)+'<p>Each game counts once per category. Review requires 200 new games on at least 30 dates and a gain above 3.5 date-grouped standard errors. This screening rule does not automatically replace the current forecast.</p></details>'

def learn85(c):
 # Each settled game supplies one independent cluster for each paired comparison.
 for uid,raw,body in list(c.execute('select uid,t.body,f.body from trial85 t join finals83 f using(uid) where t.result is null')):
  r=json.loads(raw);f=json.loads(body);bins=collections.defaultdict(lambda:[0,0]);scores=collections.defaultdict(list)
  def add(group,key,p,q,y):
   bins[key][0]+=y-p;bins[key][1]+=1
   scores[group].append([(p-y)**2,(q-y)**2])
  x,y=f['score'];add('Winner',*r['winner'],int(x>y))
  for k,v in [('Margin',x-y),('Total',x+y)]:
   if k in r:
    a,b=r[k];bins[k]=[v-a,1];scores[k].append([abs(a-v),abs(b-v)])
  for team,name,k,t,key,p,q in r['props']:
   z=f['teams'].get(team,{}).get(name)
   if z:add(stats83[k],key,p,q,int(z[1][k]>=t))
  with c:c.execute('update trial85 set result=? where uid=? and result is null',(json.dumps([bins,{k:[mean(v) for v in zip(*s)] for k,s in scores.items()}]+([grade87(r,f)] if "test87" in r else [])),uid))
def freeze85(c,uid,start,h,o,d,snap):
 if not snap[0].startswith('Model 3'):return
 row=c.execute('select info,raw from card83 where uid=? order by stamp desc limit 1',(uid,)).fetchone()
 if not row:return
 info=json.loads(row[0]);lines=info['lines'];sim=info['sim']
 adv=c.execute('select prob from nba_forecast21 where uid=? order by created desc limit 1',(uid,)).fetchone() if c.execute("select 1 from sqlite_master where name='nba_forecast21'").fetchone() else None
 p=adv[0] if adv else c.execute('select prob from shadow2 where uid=?',(uid,)).fetchone()[0]
 bins=collections.defaultdict(lambda:[0,0])
 for result, in c.execute('select result from trial85 where result is not null and day<? order by day desc limit 1200',(d,)):
  for k,(s,n) in json.loads(result)[0].items():bins[k][0]+=s;bins[k][1]+=n
 def shift(k):
  s,n=bins[k];return s/(n+100)
 def bounded(p):return min(.999,max(.001,p))
 units,defense=features85(c,d,h,o,lines);delta=units[0][1]-units[1][1]
 key='W'+str(int(p*5))
 r=dict(winner=[key,p,bounded(p+shift(key)+max(-.04,min(.04,.008*delta)))],props=[],units=units,pairs=[],gid=lines[0].get('gid',''))
 for k in ('Margin','Total'):
  a=sim[k.lower()];r[k]=[a,a+shift(k)+(delta*.25 if k=='Margin' else 0)]
 for team,(players,_),listed in snap[1]:
  opponents=lines[int(team==h)].get('starters',[])
  for name,status,mins,n,markets in players:
   if n<5:continue
   namekey=norm78(name);exposure=points=0
   for opp in opponents:
    poss,pts=defense[namekey,norm78(opp)]
    if poss>=10:
     r['pairs'].append([name,opp,poss,pts]);exposure+=poss;points+=pts
   baseline=markets[0][0]/max(10,mins*2)
   adj=max(-.025,min(.025,(points-baseline*exposure)/(exposure+150)*.25))
   for k,(_,rates) in enumerate(markets):
    ceiling=1
    for label in rates:
     t,pc=label.split();v=float(pc[:-1])/100
     key=stats83[k]+'/'+t+'/'+str(min(4,int(v*5)))
     ceiling=min(ceiling,bounded(v+shift(key)+(adj if k in (0,6,9,10) else 0)))
     r['props'].append([team,namekey,k,int(t[:-1]),key,v,ceiling])
 r["test87"]=candidate87(r)
 stamp=utc83()
 if stamp<parse83(start) and stamp.astimezone(east83).date().isoformat()==d:
  with c:c.execute('insert into trial85 values(?,?,?,?,null) on conflict(uid) do update set stamp=excluded.stamp,body=excluded.body where trial85.result is null and trial85.stamp<excluded.stamp',(uid,d,stamp.isoformat(),json.dumps(r)))
def refresh85(c):
 learn85(c)
 # One optional matchup download per cycle. Retry unavailable data with backoff.
 row=c.execute('select t.uid,t.day,t.body from trial85 t left join defense85 a using(uid) where t.result is not null and (a.uid is null or (a.body is null and a.retry<?)) order by t.day desc limit 1',(time.time(),)).fetchone()
 if row:
  uid,d,b=row
  try:body=json.dumps(match85(json.loads(b)['gid']))
  except Exception:body=None
  with c:c.execute('insert or replace into defense85 values(?,?,?,?)',(uid,d,time.time()+86400,body))
archive86={"Combined": [1804, [1247, 1244, 978], 2093824, [["Winner", 1804, 0.20457978821889067, 0.2050266852296389, 0.0004468970107482373, 0.0006043926079935038], ["Margin", 1647, 11.232786885245902, 11.221987114883406, -0.01079977036249602, 0.039450889888557605], ["Total", 1647, 15.029447480267152, 15.01032435707577, -0.019123123191381097, 0.044854186099825666], ["PTS", 1647, 0.06825246082043153, 0.06823889189731025, -1.356892312127933e-05, 5.4056819284629436e-05], ["3PM", 1647, 0.11500135565272378, 0.11497292227645323, -2.843337627055076e-05, 6.240877799923343e-05], ["REB", 1647, 0.09759125988560924, 0.09764090218066471, 4.964229505546869e-05, 4.394917103466769e-05], ["AST", 1647, 0.0846568582583805, 0.08452989417102073, -0.0001269640873597655, 7.22785787236121e-05], ["BLK", 1647, 0.09781387625801621, 0.09782418248643206, 1.0306228415843388e-05, 5.3644874797181495e-05], ["STL", 1647, 0.14468514819854472, 0.14470505130565584, 1.9903107111113316e-05, 6.18374425449515e-05], ["PRA", 1647, 0.07580570671979235, 0.07572887055581425, -7.683616397810566e-05, 6.848564437060893e-05], ["DD", 1647, 0.05676625081626415, 0.056823040920199346, 5.679010393519479e-05, 5.592557689176755e-05], ["TD", 1647, 0.004799349537355578, 0.004801015689308384, 1.6661519528062343e-06, 1.2009366410144218e-05], ["PR", 1647, 0.08358716349425366, 0.08350266259779675, -8.450089645690995e-05, 7.854162521982355e-05], ["PA", 1647, 0.06968660296557688, 0.06963570307184029, -5.089989373659176e-05, 8.290939231624441e-05], ["RA", 1647, 0.11491926902823783, 0.11492189800582091, 2.6289775830745654e-06, 6.903989723110064e-05], ["STL+BLK", 1647, 0.14658426302822217, 0.14657932349342478, -4.9395347973824055e-06, 6.652116881870627e-05], ["TO", 1647, 0.11491015516312415, 0.11494427663701577, 3.412147389161846e-05, 3.700133952656742e-05], ["All props", 1647, 0.0939789014693266, 0.09395174875093495, -2.715271839164035e-05, 3.6298910968656104e-05]], [["PTS10+", 32716, 0.5006523107959409, 0.4933044844238205, 0.49379508497371316, 0.15440413843379386, 0.15441901237342048], ["PTS15+", 32716, 0.304852304682724, 0.29526972105521343, 0.29786648734564125, 0.1295448872111505, 0.12953293176183608], ["PTS20+", 32716, 0.17057959408240617, 0.16067124519482734, 0.16276439662550435, 0.08854275852793739, 0.08846633173973374], ["PTS25+", 32716, 0.08755177894608142, 0.08124123233791557, 0.08103068834820883, 0.05265691618779802, 0.05255642737581664], ["PTS30+", 32716, 0.04180929820271427, 0.038573723229570415, 0.036587602396380974, 0.02788237146961731, 0.027781803134843408], ["PTS35+", 32716, 0.015866395647389658, 0.014726669876974323, 0.013968700330113706, 0.012310056455556915, 0.012259842563026216], ["PTS40+", 32716, 0.006088397114561683, 0.005990515475736987, 0.005196234258466805, 0.004851064372172638, 0.0048477545997225495], ["3PM1+", 32716, 0.5892585585034845, 0.5832284715274403, 0.5834454089742023, 0.1689255184313486, 0.16891899544657926], ["3PM2+", 32716, 0.34843571952561436, 0.34157973602379604, 0.34292089497493583, 0.17036563763907567, 0.17039533653141584], ["3PM3+", 32716, 0.18778677099889962, 0.1824301931097948, 0.18272404939479153, 0.12193127154908913, 0.1218902247495114], ["3PM4+", 32716, 0.09556828463137303, 0.09088252474085212, 0.09154542120063577, 0.07251464763418511, 0.07246350268404116], ["3PM5+", 32716, 0.04531250764152097, 0.04206311650539429, 0.04105025064188776, 0.03664287009414354, 0.036509089003638404], ["REB4+", 32716, 0.5009851448832375, 0.49811529376926006, 0.49620980559970657, 0.17467813161755716, 0.17473411353208276], ["REB6+", 32716, 0.2838828402005136, 0.28858762756065, 0.2827362758283409, 0.14000339635040956, 0.14005409996953758], ["REB8+", 32716, 0.1496955618046216, 0.15051302639165243, 0.1479704120308106, 0.0881734223010148, 0.08823728429974381], ["REB10+", 32716, 0.07641297835921262, 0.07635825096192951, 0.07525369849614867, 0.05092072628071891, 0.05096700310597963], ["REB12+", 32716, 0.03630217630517179, 0.0365557148685978, 0.035976280718914296, 0.027090968150140605, 0.027123662071056414], ["AST2+", 32716, 0.566183885560582, 0.5645999484658129, 0.563760850959775, 0.167404480315442, 0.16737533817421538], ["AST4+", 32716, 0.28384946203692385, 0.27259097426853335, 0.27081550311774055, 0.12291823636752659, 0.1227404153895122], ["AST6+", 32716, 0.13624092187308962, 0.12409654798675993, 0.12357867709988996, 0.07141315179117251, 0.07116380352829442], ["AST8+", 32716, 0.06104532950238416, 0.05642222947013728, 0.05394913803643477, 0.038609910899865506, 0.03840438661478919], ["AST10+", 32716, 0.026410747035089863, 0.024478220971806186, 0.022802298569507273, 0.018587009353221665, 0.018497399905977475], ["BLK1+", 32716, 0.31764986550923097, 0.32316709939312765, 0.3188653869666218, 0.18719244458368992, 0.18723760310802026], ["BLK2+", 32716, 0.09696646900599097, 0.1010021832840912, 0.0978420344785426, 0.07676653444797651, 0.07679248877108596], ["BLK3+", 32716, 0.02923844602029588, 0.030835791493879074, 0.030199290866854137, 0.0261974329074459, 0.026176982193436567], ["STL1+", 32716, 0.5016976708644089, 0.5019392329513864, 0.5, 0.22479574199168603, 0.22483065167535532], ["STL2+", 32716, 0.19841575987284513, 0.20071668749587757, 0.19812935566695195, 0.1472186713534662, 0.14724236511937955], ["STL3+", 32716, 0.06520063577454457, 0.06582657064954743, 0.06501406039858174, 0.05830701461058809, 0.058304163160682584], ["PRA15+", 32716, 0.5564890879080573, 0.5495542523521308, 0.5482332803521213, 0.1443944863369605, 0.14437765727330346], ["PRA20+", 32716, 0.4041298141582101, 0.391478093105075, 0.3937522924562905, 0.13628320347842032, 0.13626401080826026], ["PRA25+", 32716, 0.2742847842034479, 0.2600227458297389, 0.2612788849492603, 0.1124274706259934, 0.11227656914107678], ["PRA30+", 32716, 0.17639280474385619, 0.16414862928388468, 0.16233647145127766, 0.08288667810857073, 0.08255321738677003], ["PRA35+", 32716, 0.10572857317520479, 0.09698490955702443, 0.09496882259444919, 0.05641306822349921, 0.056086964384729314], ["PRA40+", 32716, 0.057919550067245376, 0.055153589911487194, 0.052634796429881406, 0.03528073340261646, 0.035242228520014886], ["PRA45+", 32716, 0.030316420100256758, 0.027710662467946023, 0.02543098178261401, 0.01938726830908424, 0.019239758460501265], ["PRA50+", 32716, 0.013809145372294902, 0.01293343728124643, 0.011676244039613645, 0.00963629221176183, 0.009609272094360712], ["DD1+", 32716, 0.07676045360068469, 0.07730421333071867, 0.07601785059298202, 0.05493396267881159, 0.05497295351311711], ["TD1+", 32716, 0.004299272527203815, 0.005552788313084864, 0.005043403839100134, 0.004499888708888618, 0.0045032560657576265], ["PR15+", 32716, 0.47624654603252237, 0.46769281862346335, 0.46824183885560583, 0.15041718260178505, 0.1504388475838609], ["PR20+", 32716, 0.3169043587235604, 0.3052231092474909, 0.30740310551412153, 0.1306335339589192, 0.13057718649125785], ["PR25+", 32716, 0.19561899376451886, 0.18027306653421968, 0.18015649834943148, 0.0946369725210906, 0.09418935457167316], ["PR30+", 32716, 0.11046701919550067, 0.10252048187027243, 0.10068468027876268, 0.06215118905122875, 0.06199428155384559], ["PR35+", 32716, 0.05669782369482822, 0.05279400849585493, 0.05067856706198802, 0.03666006981293557, 0.03653059405499844], ["PR40+", 32716, 0.02717630517178139, 0.024583805934127713, 0.022741166401760608, 0.01848396980070913, 0.018393641308662015], ["PA15+", 32716, 0.40677631739821496, 0.3962189074365015, 0.39873456412764396, 0.13712210698129357, 0.13714257369001914], ["PA20+", 32716, 0.25649024941924436, 0.24679620965319632, 0.2504584912581, 0.10858969498104905, 0.10858599577894702], ["PA25+", 32716, 0.15601280718914293, 0.14527459843291837, 0.1466255043403839, 0.07555120995843011, 0.0753919718269561], ["PA30+", 32716, 0.08851595549578187, 0.08049620237004447, 0.07898276072869544, 0.04786197279618535, 0.04761762590222184], ["PA35+", 32716, 0.04441817459347108, 0.041797536265034206, 0.039980437706321065, 0.027714917991196967, 0.02767019385782169], ["PA40+", 32716, 0.020721879202836538, 0.019309204274780205, 0.016903044381953784, 0.01402876766719648, 0.013864352828537633], ["RA5+", 32716, 0.6358368382442842, 0.6280948809475995, 0.6276134001711701, 0.1531839339161267, 0.15320107706616656], ["RA8+", 32716, 0.3862508252842646, 0.3764509783001118, 0.37721604108081674, 0.1525652520479276, 0.15255408389406291], ["RA10+", 32716, 0.25468816481232426, 0.24670451159982418, 0.24440640665117985, 0.12437333769409464, 0.12429479010884921], ["RA12+", 32716, 0.16119100745812448, 0.15370990507396992, 0.15221909768920405, 0.09091597301014794, 0.09084165106925551], ["RA15+", 32716, 0.07295784937033868, 0.06761917514196174, 0.06608387333414843, 0.04638296426824796, 0.04631219393967983], ["STL+BLK1+", 32716, 0.637149865509231, 0.6390550113648339, 0.6386171903655704, 0.20193082225822226, 0.20188924478338025], ["STL+BLK2+", 32716, 0.3396495292823083, 0.3452260800199532, 0.34328768798141585, 0.19787299235847902, 0.19784741765743757], ["STL+BLK3+", 32716, 0.15812455679178383, 0.1627414070290582, 0.16123609243183765, 0.12219761734319598, 0.12224155913059255], ["STL+BLK4+", 32716, 0.06750776378530382, 0.06793257479404921, 0.06794840445042181, 0.059153997126788115, 0.05914607366712365], ["TO1+", 32716, 0.6443356156009293, 0.6466112806155374, 0.6460753148306639, 0.1860841408485145, 0.18612909655328172], ["TO2+", 32716, 0.3523999877735664, 0.354464133915098, 0.3573175204792762, 0.17777569189387454, 0.1778058608956682], ["TO3+", 32716, 0.17435065411419487, 0.17546707086872323, 0.17514366059420466, 0.11376761657904388, 0.11383178372336758], ["TO4+", 32716, 0.0802397909279863, 0.07981764746158403, 0.08038880058686881, 0.06240236511187187, 0.06240789906306008], ["TO5+", 32716, 0.033581030688348217, 0.03409148742633504, 0.03441741044137425, 0.02957834469372784, 0.0295951069314096]]], "2025\u201326": [1322, [924, 922, 734], 1584000, [["Winner", 1322, 0.19963793660951096, 0.20041316611971205, 0.000775229510201092, 0.000742022523665836], ["Margin", 1243, 11.178278358809331, 11.182350182592439, 0.00407182378310722, 0.04557067632494789], ["Total", 1243, 15.191954947707158, 15.178148608539317, -0.01380633916784113, 0.05368438489672483], ["PTS", 1243, 0.06874427624180246, 0.0687075080272947, -3.676821450776524e-05, 6.512027365670072e-05], ["3PM", 1243, 0.11455136186920051, 0.11451541450149699, -3.594736770351492e-05, 7.398817174786902e-05], ["REB", 1243, 0.09818256299430336, 0.0982166321898305, 3.406919552713383e-05, 5.467990389003469e-05], ["AST", 1243, 0.08491264668188031, 0.08478143809156688, -0.0001312085903134308, 8.1958050905971e-05], ["BLK", 1243, 0.0978935001598816, 0.09789215421087598, -1.3459490056239032e-06, 6.49308387589e-05], ["STL", 1243, 0.1454660445115928, 0.14550870210510047, 4.2657593507661185e-05, 7.524808999295479e-05], ["PRA", 1243, 0.07661453451407589, 0.07650654411775794, -0.00010799039631795293, 7.8704089126554e-05], ["DD", 1243, 0.05721373546426873, 0.05724897641225801, 3.524094798928318e-05, 5.95166805482549e-05], ["TD", 1243, 0.005159725547603482, 0.0051607089696156854, 9.83422012203368e-07, 1.5832800997817116e-05], ["PR", 1243, 0.08446193904359685, 0.084336786318326, -0.00012515272527084675, 8.9714227500905e-05], ["PA", 1243, 0.0705148048655072, 0.0704219224296702, -9.288243583699396e-05, 0.00010028058512659386], ["RA", 1243, 0.11572451203281935, 0.1157035733103538, -2.0938722465543846e-05, 7.733619522702143e-05], ["STL+BLK", 1243, 0.14715065605591515, 0.14715598385431872, 5.327798403564898e-06, 8.148895056429055e-05], ["TO", 1243, 0.11491070187922127, 0.11496440684540545, 5.370496618417597e-05, 4.4461784735348094e-05], ["All props", 1243, 0.09447578624682688, 0.09443282306345988, -4.2963183367009106e-05, 4.2160991263323645e-05]], [["PTS10+", 24750, 0.5053149090909091, 0.4979520727864132, 0.49737373737373736, 0.1542430404040404, 0.15425962085264278], ["PTS15+", 24750, 0.3095340202020202, 0.29945042386530496, 0.3002020202020202, 0.1303021656969697, 0.1302600325885381], ["PTS20+", 24750, 0.1739872727272727, 0.16347844941655745, 0.1641212121212121, 0.08919778614141412, 0.08903402218808175], ["PTS25+", 24750, 0.08961296969696969, 0.0832436599984312, 0.08181818181818182, 0.05315027842424243, 0.053026193263991134], ["PTS30+", 24750, 0.04287066666666667, 0.03965292232232626, 0.0374949494949495, 0.028710118505050505, 0.02860206128785147], ["PTS35+", 24750, 0.016387838383838386, 0.01512431291141183, 0.013939393939393939, 0.012448735636363638, 0.012370641606427495], ["PTS40+", 24750, 0.006466545454545455, 0.006282168610093555, 0.00501010101010101, 0.004728382343434343, 0.004719610196780882], ["3PM1+", 24750, 0.5882621414141415, 0.5823351783007938, 0.5811717171717171, 0.16849211612121215, 0.16848027832490597], ["3PM2+", 24750, 0.3481691313131313, 0.34115164792570746, 0.3399191919191919, 0.16972704791919196, 0.16970451589801666], ["3PM3+", 24750, 0.18787155555555554, 0.1823595501290872, 0.1817777777777778, 0.12104973232323234, 0.12101585664505253], ["3PM4+", 24750, 0.09610513131313131, 0.09105711080078041, 0.09094949494949495, 0.07184469543434342, 0.0718072251084412], ["3PM5+", 24750, 0.04569418181818182, 0.04251723263894314, 0.040929292929292926, 0.03654081329292929, 0.03640520780320488], ["REB4+", 24750, 0.5031908282828284, 0.5009988063098729, 0.4987070707070707, 0.17335244028282826, 0.17339821511028772], ["REB6+", 24750, 0.2857090909090909, 0.2920360818965342, 0.2866262626262626, 0.14163328210101012, 0.1416454070742608], ["REB8+", 24750, 0.15074460606060605, 0.15243057448182742, 0.14909090909090908, 0.08964724440404039, 0.08971432048874692], ["REB10+", 24750, 0.07670044444444445, 0.07704682218759006, 0.0745050505050505, 0.051356421010101, 0.05139540183801157], ["REB12+", 24750, 0.03639830303030303, 0.03684484199205091, 0.035676767676767675, 0.027296872, 0.027317544805951187], ["AST2+", 24750, 0.5675622222222223, 0.5666221691372082, 0.5615353535353536, 0.16658183915151514, 0.16660120490014327], ["AST4+", 24750, 0.2853361212121212, 0.2748342147636375, 0.2697373737373737, 0.12349414387878789, 0.1232458849774777], ["AST6+", 24750, 0.13695882828282827, 0.12486459520525812, 0.12367676767676768, 0.07227462864646464, 0.07198259847990064], ["AST8+", 24750, 0.06139975757575757, 0.05718216373599616, 0.054303030303030304, 0.03852352113131313, 0.03833936654033321], ["AST10+", 24750, 0.026813535353535353, 0.025045757772308937, 0.023313131313131313, 0.018855097575757575, 0.018765063258075393], ["BLK1+", 24750, 0.31792004040404037, 0.32485774415445895, 0.3174949494949495, 0.18604426436363633, 0.18608144037743515], ["BLK2+", 24750, 0.09803652525252525, 0.10285701399540002, 0.09911111111111111, 0.07741326488888889, 0.07742844495333008], ["BLK3+", 24750, 0.02960230303030303, 0.031322271097939065, 0.03082828282828283, 0.026580761252525252, 0.02654948752212062], ["STL1+", 24750, 0.5047812121212121, 0.5063281907946675, 0.5014949494949495, 0.22454417030303034, 0.22459530117931123], ["STL2+", 24750, 0.20135745454545453, 0.2043964825070874, 0.2012121212121212, 0.14854160311111111, 0.14861419887660535], ["STL3+", 24750, 0.06584129292929293, 0.06663056632240057, 0.06642424242424243, 0.05944054133333333, 0.0594373848517005], ["PRA15+", 24750, 0.5606587070707071, 0.5542062118808027, 0.5523232323232323, 0.14424926913131314, 0.1442085175351795], ["PRA20+", 24750, 0.40896145454545446, 0.3959258459057435, 0.39676767676767677, 0.13744628266666667, 0.13739270216115435], ["PRA25+", 24750, 0.2788298585858586, 0.26418340886603686, 0.264040404040404, 0.11359717701010101, 0.11339578219598773], ["PRA30+", 24750, 0.1801140606060606, 0.1681563465597794, 0.16404040404040404, 0.08300907414141413, 0.08263684997827028], ["PRA35+", 24750, 0.10821038383838383, 0.0997763509511042, 0.09604040404040404, 0.057167043595959595, 0.05676551461750422], ["PRA40+", 24750, 0.05946363636363637, 0.05700960016781305, 0.05393939393939394, 0.036572034949494944, 0.036513191132560206], ["PRA45+", 24750, 0.03131822222222222, 0.02867110675533812, 0.02585858585858586, 0.019998726464646465, 0.019825848303529927], ["PRA50+", 24750, 0.014186262626262627, 0.01329753162171985, 0.011797979797979799, 0.009841017212121212, 0.009800129031305041], ["DD1+", 24750, 0.07727725252525253, 0.07827115403528374, 0.07555555555555556, 0.05526771983838384, 0.055284641550728084], ["TD1+", 24750, 0.004616727272727273, 0.005998597953179288, 0.005494949494949495, 0.004814565737373737, 0.0048178878849861875], ["PR15+", 24750, 0.48076315151515153, 0.47225704199861473, 0.47224242424242424, 0.15082231604040403, 0.15085901981021468], ["PR20+", 24750, 0.32181159595959596, 0.30983336974392706, 0.3094141414141414, 0.13124553127272728, 0.13111680211191518], ["PR25+", 24750, 0.19997486868686867, 0.18454600216377812, 0.18206060606060606, 0.09499379038383837, 0.09445353228624283], ["PR30+", 24750, 0.11372088888888887, 0.10603706539291409, 0.10242424242424242, 0.06325890004040403, 0.06305296591135812], ["PR35+", 24750, 0.058527838383838376, 0.054833779096588244, 0.05175757575757576, 0.03783052137373737, 0.03767696595857261], ["PR40+", 24750, 0.02804618181818182, 0.025306676465639732, 0.02290909090909091, 0.019205064606060605, 0.01907192478572023], ["PA15+", 24750, 0.41200981818181814, 0.4010311860624191, 0.4017373737373737, 0.13882872884848485, 0.13879054314556805], ["PA20+", 24750, 0.2608652121212121, 0.2502664533570922, 0.2515151515151515, 0.1098530703030303, 0.10975133713617433], ["PA25+", 24750, 0.1590603636363636, 0.14781371507832794, 0.14723232323232324, 0.07552488064646465, 0.07531338122017445], ["PA30+", 24750, 0.09044339393939395, 0.0825782904000193, 0.0795959595959596, 0.04821794351515151, 0.0479299734695872], ["PA35+", 24750, 0.04550573737373738, 0.042842387288300234, 0.04056565656565657, 0.028185826060606062, 0.02813088372425624], ["PA40+", 24750, 0.021484080808080806, 0.020036812776432343, 0.017212121212121213, 0.014328426222222223, 0.014158837118206553], ["RA5+", 24750, 0.6388602424242424, 0.6315869574798887, 0.6282020202020202, 0.15139902193939395, 0.15136716573133002], ["RA8+", 24750, 0.38911046464646465, 0.37920052465391385, 0.37947474747474746, 0.15360574254545453, 0.1536065909738117], ["RA10+", 24750, 0.2576982626262626, 0.2503737490988029, 0.24686868686868688, 0.12653448622222221, 0.12644327286184948], ["RA12+", 24750, 0.16326888888888888, 0.15636568654445018, 0.15244444444444444, 0.09238157878787878, 0.09222991003572419], ["RA15+", 24750, 0.07331066666666666, 0.06812128159322227, 0.06622222222222222, 0.04670193507070707, 0.04662595195672543], ["STL+BLK1+", 24750, 0.6396229898989899, 0.641993525434566, 0.638020202020202, 0.20091757676767677, 0.2008909385278563], ["STL+BLK2+", 24750, 0.3429815353535354, 0.34938850145843886, 0.34614141414141414, 0.19795820505050507, 0.19794107333591776], ["STL+BLK3+", 24750, 0.160573898989899, 0.16560632260273747, 0.1644040404040404, 0.12384681915151516, 0.12390850753408905], ["STL+BLK4+", 24750, 0.06850226262626263, 0.06882887390665167, 0.06933333333333333, 0.0602776722020202, 0.06028239191550336], ["TO1+", 24750, 0.6425441616161617, 0.6452216368627453, 0.6433939393939394, 0.1870274812121212, 0.18711668312763677], ["TO2+", 24750, 0.35032298989898986, 0.3517116809103273, 0.3541010101010101, 0.17750119741414142, 0.17753171693580622], ["TO3+", 24750, 0.1725339393939394, 0.1737706548824912, 0.17397979797979798, 0.11298784052525254, 0.11307322857086057], ["TO4+", 24750, 0.07934666666666666, 0.07876658501259132, 0.07975757575757576, 0.06191692379797979, 0.06195029711999411], ["TO5+", 24750, 0.032918020202020205, 0.033307967617629906, 0.034545454545454546, 0.0297366696969697, 0.029755695225241727]]], "2026\u201327": [482, [323, 322, 244], 509824, [["Winner", 482, 0.21813399533009387, 0.21768036212450068, -0.0004536332055931902, 0.0009459876102825822], ["Margin", 404, 11.400495049504949, 11.34393935953111, -0.05655568997383931, 0.07677787157381857], ["Total", 404, 14.529455445544553, 14.493973999231246, -0.035481446313307075, 0.07839426574794064], ["PTS", 404, 0.06673927624428283, 0.06679708533896697, 5.7809094684141415e-05, 8.846165029095123e-05], ["3PM", 404, 0.11638586622925703, 0.11638055139593496, -5.314833322070389e-06, 0.00011289627108979029], ["REB", 404, 0.09577197829128554, 0.0958695348504838, 9.755655919825579e-05, 6.190207903494369e-05], ["AST", 404, 0.08386986565835504, 0.08375596077191468, -0.00011390488644036356, 0.00015247472540031763], ["BLK", 404, 0.09756889479757402, 0.09761505166097706, 4.615686340303515e-05, 8.844190547116398e-05], ["STL", 404, 0.14228253899775564, 0.14223243263310703, -5.010636464861107e-05, 9.5109022532502e-05], ["PRA", 404, 0.07331715981807349, 0.0733361768986459, 1.901708057240603e-05, 0.00013570712179674136], ["DD", 404, 0.0553894601789629, 0.05551255127507824, 0.0001230910961153367, 0.00013554087051533773], ["TD", 404, 0.003690568891964137, 0.0036943356214322086, 3.76672946807155e-06, 4.925832246725237e-06], ["PR", 404, 0.08089571297981406, 0.08093628689329713, 4.0573913483069046e-05, 0.00015665487544229228], ["PA", 404, 0.06713844711999926, 0.06721671628524974, 7.82691652504719e-05, 0.00013216494124640584], ["RA", 404, 0.1124417515661219, 0.11251689205647823, 7.51404903563263e-05, 0.0001516755507771844], ["STL+BLK", 404, 0.1448416230940084, 0.1448050937196843, -3.65293743240791e-05, 0.0001032833549635529], ["TO", 404, 0.11490847306384515, 0.11488234136714366, -2.613169670148685e-05, 6.0407951915609725e-05], ["All props", 404, 0.09245011983954239, 0.09247161169531992, 2.1491855777530655e-05, 6.998121427039039e-05]], [["PTS10+", 7966, 0.4861658297765503, 0.4788646385822226, 0.48267637459201607, 0.1549046626914386, 0.15491423458522668], ["PTS15+", 7966, 0.2903064273160934, 0.2822804674084944, 0.2906100928948029, 0.12719205736881747, 0.12727386253501255], ["PTS20+", 7966, 0.1599920913884007, 0.1519493892460677, 0.15854883253828772, 0.08650761749937232, 0.08670254331434918], ["PTS25+", 7966, 0.08114775295003766, 0.07501978059328063, 0.0785839819231735, 0.05112406213909114, 0.051096886108892355], ["PTS30+", 7966, 0.03851167461712277, 0.035220700690566265, 0.033768516193823754, 0.025310599045945268, 0.025233298328547954], ["PTS35+", 7966, 0.014246296761235252, 0.013491211039122418, 0.014059753954305799, 0.01187918654280693, 0.011915594970234155], ["PTS40+", 7966, 0.004913507406477531, 0.005084362440923399, 0.005774541802661311, 0.005232231860406728, 0.005245893436379122], ["3PM1+", 7966, 0.5923543811197589, 0.5860038929885876, 0.5905096660808435, 0.17027207971378358, 0.17028206960693734], ["3PM2+", 7966, 0.34926399698719557, 0.3429097862908931, 0.35224704996233996, 0.17234970687923679, 0.1725416848463329], ["3PM3+", 7966, 0.18752334923424557, 0.18264967764061502, 0.18566407230730606, 0.12467017386392165, 0.12460684671603887], ["3PM4+", 7966, 0.09390032638714536, 0.09034009378639254, 0.09339693698217424, 0.07459615867436604, 0.07450252728812085], ["3PM5+", 7966, 0.0441266633191062, 0.04065219831491802, 0.041426060758222444, 0.03695995593773537, 0.03683184317269814], ["REB4+", 7966, 0.49413218679387394, 0.4891563513414208, 0.48845091639467736, 0.17879699435099172, 0.17888468922118986], ["REB6+", 7966, 0.27820876223951796, 0.2778734366476278, 0.27065026362038663, 0.13493941539040927, 0.1351099811091434], ["REB8+", 7966, 0.14643622897313582, 0.1445552916148722, 0.1444890785839819, 0.08359432400200854, 0.08364819998166355], ["REB10+", 7966, 0.07551983429575695, 0.07421889145463616, 0.07757971378358021, 0.04956704255586242, 0.04963598771333707], ["REB12+", 7966, 0.03600351493848857, 0.03565741003487141, 0.03690685413005272, 0.02645123424554356, 0.026521277224377346], ["AST2+", 7966, 0.5619014561888024, 0.558317000735831, 0.5706753703238765, 0.16996038902837057, 0.16978053507771584], ["AST4+", 7966, 0.27923047953803665, 0.2656213279901217, 0.2741652021089631, 0.12112891790107959, 0.1211699443498253], ["AST6+", 7966, 0.1340104192819483, 0.12171026018135823, 0.12327391413507406, 0.06873658234998745, 0.0686198448222621], ["AST8+", 7966, 0.05994413758473512, 0.0540611482399079, 0.05284961084609591, 0.03887831998493598, 0.038606401031408], ["AST10+", 7966, 0.02515930203364299, 0.02271490992329462, 0.021215164448907857, 0.017754071428571428, 0.017665782034470633], ["BLK1+", 7966, 0.31681044438865175, 0.31791434294786647, 0.3231232739141351, 0.1907597883504896, 0.19082974817229126], ["BLK2+", 7966, 0.09364185287471755, 0.09523930855337401, 0.09389907105197087, 0.07475717235751946, 0.0748166018126951], ["BLK3+", 7966, 0.028107958825006277, 0.029324321471222176, 0.028245041426060758, 0.025006449158925435, 0.025019625065024507], ["STL1+", 7966, 0.4921172483052975, 0.48830294038030836, 0.4953552598543811, 0.22557736379613355, 0.22556187497150043], ["STL2+", 7966, 0.1892760482048707, 0.18928373161746392, 0.1885513432086367, 0.14310838250062766, 0.14298013997610326], ["STL3+", 7966, 0.0632101431082099, 0.06332859263007529, 0.06063268892794376, 0.0547851985940246, 0.05478329486383432], ["PRA15+", 7966, 0.5435342706502637, 0.5351008254961648, 0.535525985438112, 0.14484566959578207, 0.1449031667534149], ["PRA20+", 7966, 0.38911812703991966, 0.37765912727322165, 0.3843836304293246, 0.13266956929450163, 0.13275721806608995], ["PRA25+", 7966, 0.2601634446397188, 0.2470957548495262, 0.2526989706251569, 0.10879324604569421, 0.10879922504001648], ["PRA30+", 7966, 0.16483103188551343, 0.15169683383091015, 0.1570424303288978, 0.08250639919658548, 0.08229337472550573], ["PRA35+", 7966, 0.09801770022596033, 0.08831202799746206, 0.09163946773788602, 0.05407050100426814, 0.05397873964694636], ["PRA40+", 7966, 0.05312214411247803, 0.049387050388004256, 0.048581471252824505, 0.03126871817725333, 0.03129340543936003], ["PRA45+", 7966, 0.027203866432337437, 0.024726605712616565, 0.024102435350238514, 0.017487495606326887, 0.0174188039519701], ["PRA50+", 7966, 0.01263745920160683, 0.011802212710983159, 0.011298016570424303, 0.00900022093899071, 0.009016288264411913], ["DD1+", 7966, 0.07515478282701481, 0.07429997250245032, 0.07745418026613106, 0.053896994350991705, 0.054004552944340874], ["TD1+", 7966, 0.0033129550590007533, 0.0041676780202983986, 0.003640472006025609, 0.0035222014812955056, 0.0035257093012701943], ["PR15+", 7966, 0.4622136580466985, 0.45351198400947934, 0.45581220185789606, 0.1491584514185287, 0.1491333915705222], ["PR20+", 7966, 0.30165779563143363, 0.2908992393897461, 0.30115490836053227, 0.12873208611599296, 0.12890062527970017], ["PR25+", 7966, 0.18208548832538288, 0.16699724970876498, 0.1742405222194326, 0.09352835563645494, 0.09336856641756833], ["PR30+", 7966, 0.10035739392417774, 0.09159461666999862, 0.09527993974391162, 0.058709581345719304, 0.058704997364988576], ["PR35+", 7966, 0.05101205121767512, 0.0464565339329439, 0.047326136078332914, 0.033023530002510675, 0.03296886864532477], ["PR40+", 7966, 0.024473637961335677, 0.022337880042221796, 0.02221943258850113, 0.016243561009289482, 0.016286245368768614], ["PA15+", 7966, 0.39051606829023344, 0.38126737643079434, 0.389404971127291, 0.13181971039417523, 0.13202240748052446], ["PA20+", 7966, 0.24289743911624403, 0.23601432016393914, 0.24717549585739393, 0.1046644452673864, 0.10496533313880438], ["PA25+", 7966, 0.1465441877981421, 0.1373856784010472, 0.14474014561888024, 0.07563301393422044, 0.07563614927082328], ["PA30+", 7966, 0.08252749184032136, 0.07402724947751663, 0.07707757971378358, 0.04675598794878233, 0.04664717620446981], ["PA35+", 7966, 0.04103916645744414, 0.038551231617051034, 0.03816218930454431, 0.0262518280190811, 0.026238851378000583], ["PA40+", 7966, 0.01835375345217173, 0.017048557724957166, 0.015942756716043182, 0.01309774215415516, 0.01294940352282514], ["RA5+", 7966, 0.626443258850113, 0.6172451578526764, 0.6257845844840573, 0.15872957431584234, 0.15889895624482636], ["RA8+", 7966, 0.37736605573688176, 0.36790826272685034, 0.37019834295756965, 0.14933249535525986, 0.14928399222650304], ["RA10+", 7966, 0.24533592769269394, 0.23530435743214603, 0.23675621390911372, 0.11765874742656289, 0.11761955182906562], ["RA12+", 7966, 0.15473512427818226, 0.14545851273221913, 0.15151895556113482, 0.08636240246045694, 0.08652839354727458], ["RA15+", 7966, 0.07186166206377104, 0.06605915321518564, 0.06565402962591012, 0.04539193648004017, 0.04533736203886658], ["STL+BLK1+", 7966, 0.6294659804167713, 0.6299251816854629, 0.6404720060256088, 0.20507892995229723, 0.20499093695312884], ["STL+BLK2+", 7966, 0.32929713783580217, 0.33229362576405064, 0.3344212904845594, 0.1976082403966859, 0.19755643372040715], ["STL+BLK3+", 7966, 0.15051456188802415, 0.15384024453237716, 0.15139342204368567, 0.117073622269646, 0.11706242619228743], ["STL+BLK4+", 7966, 0.06441790107958825, 0.06514781418183346, 0.06364549334672358, 0.05566278973135827, 0.05561558450726955], ["TO1+", 7966, 0.6499015817223198, 0.6509288406056962, 0.6544062264624655, 0.1831532252071303, 0.18306070994578896], ["TO2+", 7966, 0.35885312578458445, 0.3630158803208318, 0.36731107205623903, 0.1786285337685162, 0.1786576137209988], ["TO3+", 7966, 0.17999510419281947, 0.18073775824748833, 0.1787597288476023, 0.1161903453427065, 0.11618858011108399], ["TO4+", 7966, 0.08301468742154154, 0.08308325072703338, 0.08234998744664826, 0.06391060921416018, 0.06382964750529994], ["TO5+", 7966, 0.03564097414009541, 0.03652584786638678, 0.03401958322872207, 0.029086436103439618, 0.02909616640010844]]]}
def replay86():
 out='<details><summary>Historical replay · 1,804 NBA games · 64 player targets</summary><p>Oct 21, 2025 through Dec 28, 2026. This fixed archive compares the current approach with the adaptive calibration step alone. It excludes new defender and lineup adjustments and live predictions. See Forward validation for actual saved forecasts.</p>'
 for name,(n,(wins,trial,home),count,rows,detail) in archive86.items():
  out+=f'<details{" open" if name=="Combined" else ""}><summary>{name} · {n:,} games · {count//64:,} player appearances</summary>'
  out+=f'<p>Winners · current {wins:,}/{n:,} ({wins/n:.1%}) · trial {trial:,}/{n:,} ({trial/n:.1%}) · always home {home/n:.1%}</p>'
  out+='<p>Lower errors are better. Margin and total use points. Other rows show Brier probability error, weighted equally by game. The range estimates uncertainty in trial minus current, grouping games by date.</p>'
  out+=table(['Category','Games','Current','Trial','Change · approx. 95% range'],[[k,f'{g:,}',f'{a:.5f}',f'{b:.5f}',f'{delta:+.5f} [{delta-ci:+.5f}, {delta+ci:+.5f}]'] for k,g,a,b,delta,ci in rows])
  out+=f'<details><summary>All targets · {count:,} estimates</summary><p>Each row counts eligible appearances. A player can contribute to multiple thresholds. Rates show mean forecasts and how often the target was reached.</p>'
  out+=table(['Target','Players × games','Current','Trial','Observed','Current Brier','Trial Brier'],[[e(k[:-1].rstrip('1') if k in ('DD1+','TD1+') else re.sub(r"(?=[0-9]+\+$)(?<![0-9])"," ",k)),f'{num:,}',f'{a:.1%}',f'{b:.1%}',f'{y:.1%}',f'{x:.5f}',f'{z:.5f}'] for k,num,a,b,y,x,z in detail])
  out+='</details></details>'
 return out+'<p>Forecasts use earlier games and archived reports at least 15 minutes before tipoff when available. Calibration updates after the entire date is scored and carries into the next season. Margin, total and props require five prior team games on both sides. Props require five prior appearances and recorded participation. Absent or unmatched players are excluded. Archive game IDs seed simulations. Historical testing cannot verify live availability or eliminate model selection bias.</p></details>'

def audit85(c):
 groups=collections.defaultdict(list)
 for result, in c.execute('select result from trial85 where result is not null'):
  for k,v in json.loads(result)[1].items():groups[k].append(v)
 count,done=c.execute('select count(*),count(result) from trial85').fetchone()
 n=c.execute('select count(body) from defense85').fetchone()[0]
 out=f'<details><summary>Forward validation · {done} settled of {count} games</summary><p>All dates since installation · {n} defensive matchup files. Missing files give no adjustment. The trial learns from earlier dates only. Production stays unchanged. Each game counts once per category. Lower is better. Margin and total use absolute error, others use Brier.</p>'
 rows=[]
 for k,g in groups.items():
  a,b=map(mean,zip(*g));rows.append([k,len(g),f'{a:.5f}',f'{b:.5f}',f'{b-a:+.5f}'])
 return out+(table(['Market','Games','Current','Trial','Change'],rows) if rows else '<p>Waiting for new pregame forecasts and verified finals.</p>')+'</details>'
def context85(c,uid):
 row=c.execute('select body from trial85 where uid=?',(uid,)).fetchone()
 if not row:return ''
 r=json.loads(row[0]);a,b=r['units']
 extra=('<p>Experimental home margin · '+format(r['test87']['Margin'],'+.1f')+' points. Tracked separately from the main score forecast.</p>') if 'test87' in r else ''
 return extra+f'<details><summary>Lineup and defender evidence</summary><p>Earlier games with these five starters together · home {a[0]}, away {b[0]}. Trial uses team margins in those games. These include bench minutes. Matchups cover prior meetings against listed opposing starters with at least ten partial possessions. No assignment is guaranteed.</p>'+(table(['Scorer','Defender','Possessions','Points'],[[e(n),e(o),round(p,1),v] for n,o,p,v in r['pairs']]) if r['pairs'] else '<p>Insufficient individual matchup history.</p>')+'</details>'

def remaining85(rate,need):
 if need<=0:return 1.
 term=math.exp(-rate);cdf=term
 for i in range(1,need):term*=rate/i;cdf+=term
 return max(0.,min(1.,1-cdf))
models89={104: {'Winner': [[0.0312846062637073, 0.35523544835911497, 0.05134884861232994, 0.037032819277805766, 0.022851268408034378, -0.01796739250960319, -0.08166917170731294, -0.04617766280948896, -0.17525014143852216, -0.021836985066351466, 0.015301526291607546, -0.00045916255836865025, -0.015567275715535765, 0.0029442541087588586, -0.004069522575939106, -0.03546519143356725, -0.007903230694495134, 0.012148843977633357, 0.005039347323026716], False, 665, 0.2134495824795003, 0.21292275933148283, 0.003540752315218596, False, 0.6631578947368421, 0.649624060150376], 'Margin': [[1.2765606725910983, 2.545806575748459, 0.320762801878037, 0.20285243465785702, 0.04464838779292183, -0.048220538077498674, -0.512857447467984, -0.15907456267251452, -0.5695711133191712, -0.19666230585956324, 0.30492518101271443, 0.029755014558111664, -0.09532281301383073, 0.044735358089530115, -0.05092769881085472, 0.5998647981255973, -0.11738494426976413, 0.2265615559073348, -0.007895819280477485], False, 665, 10.540708977962462, 10.417546731814374, 0.0930220768692077, True], 'Total': [[158.46211117329256, -0.025173678385797017, -0.022886810300914967, 0.12415056161085383, 0.02279720223143836, 0.19901362788782206, 1.0260922055569577, -0.09533925444868911, -0.8063723590859657, 0.6394448621587681, -0.14881638006694312, 0.04226503502008985, -0.08615451411046342, 0.3912692783411227, 0.19930777712798567, -1.1325121518938426, 0.1205754395269154, 0.16836046575909308, -0.09479819751212286], False, 665, 14.80964557218024, 14.669999454124412, 0.1326919622847175, False], 'PTS': [[-4.855112941962345, 0.0031711402300997147, 0.028372602673872052, -0.02419787189398494, 0.0003528360170422012, 0.032836858911851015, 0.2946863495982457, 0.033438298240206936, 0.14664807751891065, 0.07595146123311969, -0.01957029046699744, 0.0857692793786686, 0.010611835717949509, -0.4608776615467377, 0.13633732688670827, 0.1607556943476589, 0.013162076841444374, -0.0036478052948932266, -0.0004143782986480913], True, 10520, 0.1206423215004124, 0.11547295962012874, 0.0005512396644201811, True], '3PM': [[-2.4177001985033435, 0.006398451242249132, -0.011750309109624404, -0.014573265674312818, 0.010513273741837609, 0.02532268411932313, -0.061137256915663456, -0.014943434038223173, 0.014367818820506419, 0.007780269358503115, 0.023573338901119883, 0.04907541259014955, 0.0034068083318997398, -1.8361018438277268, 0.4698448439434476, 1.6653655239335874, 0.11274041301206775, -0.2537536955416802, 0.08908162873261728], True, 10520, 0.1475400039771505, 0.14491026688431766, 0.0005193412003195589, True], 'REB': [[-3.377718794820458, 0.0036068650561050498, 0.1851540018790644, -0.06861601431274736, -0.005182072585614493, 0.0489559160847291, 0.4181281483167147, 0.0019224429733202008, 0.012204360564713445, 0.01574807556737926, -0.014779261626624553, -0.006896472400932769, 0.002183598660951937, -0.734195295964224, 0.2719364974358373, 0.6061700040052369, 0.09832650928514072, -0.016016025137652188, -0.005507545639250811], True, 10520, 0.11977436338890197, 0.1156888622110547, 0.0005190395748208499, True], 'AST': [[-3.513471401593843, 0.0005512610305753832, -0.07836046770990833, -0.024879983150533493, 0.011575681995331986, 0.0337757301488722, 0.16202654202729436, 0.014862433498398811, -0.006441522678258526, 0.012448808655479189, -0.0016294946672640624, 0.025390154574837103, 0.005019517063779432, -0.8578893597987648, 0.2800552391725458, 0.7581878841037235, 0.12697489342224608, -0.02791864929467585, 0.002572187898597085], True, 10520, 0.11401487728702309, 0.11051395099592405, 0.0005028510543972464, True], 'BLK': [[-1.772594242352771, 0.007846873218823217, -0.2838535113519507, -0.027360648700990104, 0.0032028328445318738, 0.03144739865388146, 0.1501405609672777, -0.008740477458993099, 0.014699999532851468, 0.02253755136027263, 0.017308631180066772, 0.012674601135971403, -0.005681474559708525, 1.431432790287516, 0.18613548370624444, 0.7135566020366583, 0.058219263601919445, -0.18856523825546695, 0.3053027884286672], True, 10520, 0.1751181722816815, 0.1723219552751119, 0.0005545967534624311, True], 'STL': [[-1.9978365266770721, -8.251861974096453e-05, 0.14373604947781207, 0.00399282067740258, 0.013397578544134514, 0.02717505508126279, 0.039851580503740894, 0.004684013956503529, 0.0013870558058317634, -0.01296182649639438, 0.03862758440349886, 0.058710010911295275, -0.0033637287844958427, 0.7106991639451302, -0.04506496506772985, 0.36399437549010805, 0.09288546229164729, -0.08341381502560116, 0.18616197097719936], True, 10520, 0.22892337994043738, 0.22042894469221097, 0.0009598892222950522, True], 'PRA': [[-5.125729948676749, 0.004627885609104176, 0.013506229144868546, -0.025193594193426386, -0.007956448105047469, 0.03696607139476398, 0.5247332532055006, -0.01028553050126442, 0.0685194477889003, 0.06421996227393093, -0.042600098873064395, 0.059532431924221495, 0.010428450103741892, -1.3491789861281365, 0.25249258527176344, 0.11980451696861324, 0.04213255682665474, -0.00021514048077103816, 0.0018583638079636023], True, 10520, 0.10040736285994223, 0.0974064698801416, 0.0005458537133974127, True], 'DD': [[-3.9872523929145087, 0.02427916616712534, 0.2007865848830247, -0.01524712428870561, 0.009579728140476645, 0.018630682479973997, 0.9926915078828655, -0.0019483585371256856, 0.02694810172736457, 0.02022672582410032, -0.051590600884185565, 0.013818393146333223, 0.0016712068499078667, 0.40876512751466926, 0.5422354828443678, 0.704794220673417, 0.4785977298608404, -1.3977102602139677, 3.99915046499619], False, 10520, 0.04515878105369789, 0.045004027503476325, 0.000209166137766324, False], 'TD': [[-11.426333247039075, 0.05353886667861771, 0.693513355183764, 0.03575610381835631, 0.036300874755721864, 0.03447250674027485, 0.3295603918084957, 0.003994412942619325, 0.0032826708039081147, 0.4349559647626462, 0.17676087465493964, -0.012606777316240216, -0.010260771193287936, 16.772256891094532, 0.061332822283356986, 11.621657593316256, -0.7663490539512636, -138.73879017619205, 19.901955263965572], False, 10520, 0.002431801993466899, 0.0025485194670811836, 0.00010486506267845821, False], 'PR': [[-4.230625901636234, 0.0032344979535862033, -0.015481823383344313, -0.03669992955994474, -0.005295064030075623, 0.037476787980267136, 0.43977268694415045, -0.021291616569560353, 0.07220718849280469, 0.060118329995902484, -0.02830297843228009, 0.061308502190476545, 0.00759177371087563, -0.9738969675039999, 0.2569364002106606, 0.14346366017942874, 0.04473486747408354, -0.00076299655237023, 0.0011739027917695584], True, 10520, 0.11534010213046167, 0.11157323041787712, 0.0005142215182350281, True], 'PA': [[-5.382219680836105, 0.00808243642745498, -0.16428694402502048, -0.010630382544183432, 0.0032665676314816944, 0.03566863236575594, 0.22596549504636396, -0.01001036877555317, 0.08780405797658852, 0.11971545034858552, -0.06400452884243514, 0.07697375100018415, 0.011006039683786408, -0.3625599242356408, 0.17027848803117246, 0.15553103506170785, 0.03438042289523251, -0.0020199508820502063, 0.002291562455586493], True, 10520, 0.09875880725273695, 0.09527308542925571, 0.000504433820204851, True], 'RA': [[-4.296932414854638, 0.0027269164772012137, 0.17161675964145368, -0.06003213970657113, -0.0012056913896758166, 0.043360972999426275, 0.43150517125942034, 0.002699140561513341, 0.02137741451628259, -0.008933106311158161, -0.026242177258856855, 0.009725566028248934, 0.00829180071284675, -1.1165704280944688, 0.22371757989599747, 0.36878844793497023, 0.059128045530303125, -0.00037892606339797293, 0.0016698682939953718], True, 10520, 0.1069270215348981, 0.10356995231777283, 0.0005354034221734675, True], 'STL+BLK': [[-2.368692883191329, 0.008826747343921824, -0.12341871582527837, -0.020587727461884732, 0.012655769722099234, 0.025645585600567004, 0.1432786436227194, 0.007888097616006666, 0.0110684614412698, -0.008389417025226964, 0.005230283448958929, 0.07259893521795191, -0.0070601700964602245, -0.15977414771830548, 0.10638163465551259, 0.9472253675584072, 0.0801256868952279, -0.08157884920489793, 0.009181273095828607], True, 10520, 0.19006031713665217, 0.1863086387961146, 0.0007624750048299928, True], 'TO': [[-2.400799545043596, 0.0041379585115762256, -0.06597988250971945, -0.0074941588783427006, 0.0075881452288836864, 0.03092608429033817, 0.09318685772601343, 0.03741576191213086, -0.011643272084598933, -0.08414333546334306, 0.011583671949480245, -0.03726286042138408, -0.009777210052103882, -0.012359987939078962, 0.03134343700958275, 0.8202657419390144, 0.08124581218088546, -0.06270461127599927, -0.00206330482313582], True, 10520, 0.19679884313920887, 0.19128206146015483, 0.0008435799649619194, True]}, 105: {'Winner': [[0.7750153280616804, 0.3840812461190331, 0.10187917940945768, 0.01880163449675911, 0.0007137910818921247, -0.0030071963602627903, 1.5360912729943408, -0.006793399789125692, -0.012539322611555593, 0.008384571327938663, 0.005097463745496696, 0.015219166190681064, -0.011668257473289437, 0.000774319150981588, 0.005500571684392988, 0.006066448391597755, 0.010288529137553026, -0.054142354608756285, -0.00527902444960174], True, 8051, 0.1955219187852902, 0.17982488800453783, 0.0014343033501454689, True, 0.7087318345547137, 0.7212768600173891], 'Margin': [[6.908548273786087, 2.2572418286672185, 0.7132333812808035, 0.12647026757240062, 0.024583446018738218, -0.041974613865053356, 10.013524528196898, 0.0007619653624382212, -0.009469044661728288, 0.17240806870157083, -0.04422551078212822, 0.07936006914362659, -0.028722922495015065, 0.004878862674586074, 0.04328054317278664, 0.33876377630385257, 0.09313798624919359, -0.43080293359957483, -0.09103944622499803], True, 8051, 11.330987614013603, 9.969024488178661, 0.12926725113023235, True], 'Total': [[149.75700909963552, 0.037547530037846694, 0.028677785463328456, -0.025902803847140752, 0.006410754791094617, 0.0070153556723278904, 0.997246393238747, 0.029933530514202243, 0.25404182302238315, -0.01555924046740856, -0.6685451570009645, 0.05678656841424372, 0.071195102949176, 0.6652205305650759, 0.11313487948468777, 0.6877141168823364, -0.02513360392380856, -0.2183716705053777, 0.24090429257814927], True, 8051, 14.348680083243073, 14.026933234397298, 0.05835865704694402, True], 'PTS': [[-5.214515050747569, 0.011046625730957476, 0.10054805913161236, -0.03565904448694857, 0.006081535852906216, 0.027979294355429604, 0.14075364589974784, 0.02308228797969064, 0.1631289648807807, 0.15681566107874773, -0.05552493519313779, 0.07456641470396948, 0.00771245725031427, -0.5643073443598492, 0.13106050594064964, 0.26686709519727875, 0.030628760078514606, -0.008165234821105408, 0.002057028182440207], True, 113480, 0.11186057409768374, 0.10818151580026232, 0.000181104091808139, True], '3PM': [[-2.009250007297764, 0.014293452759932464, 0.14007992761197322, -0.020388812907292973, 0.004845744957835034, 0.027044152879186642, -0.007008253420620334, -0.0037508496528317558, 0.01741394690444166, 0.07703724432385445, 0.029870356191488145, 0.037051732266611695, 0.0019039723178379028, -4.362076747229151, 0.7017862501578536, 2.3928521202257094, 0.0553797401120915, -0.3485796188762002, -0.046003512808710484], True, 113480, 0.1332599846383478, 0.13064849357142466, 0.00016775418575712105, True], 'REB': [[-4.096850538554023, 0.01152235932903628, 0.0393782170755377, -0.053890536897550405, 0.004212423459358138, 0.034482682575856224, 0.25461601121862204, 0.013687422516580198, -0.005254944773955684, 0.09703983979641574, -0.05092515337110831, 0.060126079634762, 0.0036973503069407487, -1.2759407212099734, 0.21730442926850832, 0.9098222550440435, 0.08538204225611214, -0.037845892887002124, 0.004228708079550249], True, 113480, 0.12332588848499543, 0.1193153228066768, 0.00018717084405400037, True], 'AST': [[-4.649215882185515, 0.005412337370303283, 0.022582706206097477, -0.02568635583082249, 0.012313620969355819, 0.03170697189778281, 0.03569514589582857, 0.024907076699887048, -0.015531190492694451, 0.2820898250432708, 0.037484368963698216, 0.09594986243629298, 0.003846403679859779, -2.4554870026532325, 0.30150231262378496, 1.5611550577818154, 0.11731601950208438, -0.11065080382395345, 0.0023358038141291226], True, 113480, 0.08194019943950129, 0.07917219059160802, 0.00015061234592838793, True], 'BLK': [[-1.5494388915162565, 0.006688765598357228, 0.3289997204008615, -0.02757869176201914, 0.003340544969525106, 0.01931200041489034, 0.22469127095762106, 0.0040315802290978656, -0.0015862773661519706, 0.18543249881293564, -0.016410572898705882, 0.021114484262581227, 0.0011247633259172686, -0.5498545247027039, 0.4598225956964976, 1.1588041346805653, 0.168711880245608, -0.2915284018652474, 0.2221969226809616], True, 113480, 0.15787017046183838, 0.15491499337942294, 0.00015210753590616259, True], 'STL': [[-2.023891080606785, -0.0052161705871031395, 0.4232955691567806, -0.002503717178213895, 0.01915954190090996, 0.021291127245616936, -0.02182377517988994, 0.0008153481809286469, 0.005072660350880854, 0.04463619764850521, 0.010778542363556586, 0.04051007912510924, 0.0014130166736433707, 0.0605310798098401, 0.0949434156446383, 0.8033076565595135, 0.06504485963771706, -0.10162526089604602, 0.08019251333830088], True, 113480, 0.2260057022917156, 0.21758633364400126, 0.0003353642496073453, True], 'PRA': [[-6.405368402824298, 0.012323927615085531, -0.05171775551220514, -0.03879721889093737, 0.0037917225245461222, 0.02427339686720097, 0.26401510477473655, 0.006915932789426707, 0.06665748711890021, 0.18860501451686207, -0.06710379248342993, 0.07312010085916641, 0.007794073586157513, -0.5310268515537947, 0.11185439495126152, 0.2610561418284538, 0.039093926508418614, -0.0033847160241355524, 0.003024340302303523], True, 113480, 0.0844359923243728, 0.08176353816921532, 0.00015802513372809252, True], 'DD': [[-3.554991275639074, 0.04134300553972994, 0.5367999466182917, -0.023349016187231755, 0.004880484397692255, 0.025100544627179845, 1.068715513522779, 0.037337466106763056, -0.0031586809530189585, 0.17626894084887548, -0.0744286163616367, 0.13200016870793657, 0.008187602387383109, 1.213360682997574, 0.8988362310069445, -0.12833292404578972, 0.3785908548044859, -1.72621111017079, 0.5374035976112616], True, 113480, 0.027263809413129614, 0.026932803162470004, 4.951305382421544e-05, True], 'TD': [[-11.391351858007049, 0.015125674545245158, -0.7118561406042279, 0.026362614064873603, 0.020506421706038298, 0.022833758428693198, 0.23515458626730834, 0.07488690643663647, 0.09246103278113842, 0.41720201056536077, 0.09033133898057275, 0.29846576670654873, 0.020018737179185724, 58.84871969059523, 0.0793317104397218, -2.5627999007261897, 0.3135409007685715, -136.56145975195528, -0.7202541644821219], True, 113480, 0.00023917920635606183, 0.00022950110383971605, 1.3788437696511738e-06, True], 'PR': [[-5.372612140115455, 0.011727111411569692, 0.08467551679595439, -0.04497446151000179, 0.0024584926132928497, 0.02936891890657847, 0.2683487169518913, 0.006026831176537412, 0.05806015647487523, 0.16498659097731525, -0.0581583427636043, 0.06000921614320343, 0.005712830149021287, -0.5059863629664497, 0.14692874160610364, 0.27959883256402973, 0.03770568781231674, -0.004391887719748555, 0.002117239422134313], True, 113480, 0.11179259205411775, 0.10815569851002808, 0.0001751964453623013, True], 'PA': [[-6.309922217389943, 0.013240321321843506, -0.09431581898195636, -0.023627558252717038, 0.004145497034575636, 0.02780903532508595, 0.1210618981704585, 0.011309712237983358, 0.11443504880393733, 0.19478601259535305, -0.04496931338555513, 0.07761691734058966, 0.009774996093079212, -0.6179819638621192, 0.12497159219593364, 0.2789174005939581, 0.03831256340976994, -0.005601495215806672, 0.002951361476808626], True, 113480, 0.08051390891048209, 0.0780419573987198, 0.0001565647482695051, True], 'RA': [[-5.8130888155962275, 0.00956027127996546, -0.0783566273613385, -0.0491226211791985, 0.002273197383941515, 0.0351830895508759, 0.31222704427685116, 0.022269720036210167, -0.0071016956525762134, 0.2113699433743686, -0.04454215163507752, 0.09136909528703992, 0.0053512241572162035, -0.6508998347552154, 0.12245653788036448, 0.7263220313365574, 0.07330489525318523, -0.022818670279074034, 0.007060539206870387], True, 113480, 0.08375798586487078, 0.08094385369050729, 0.00014840819207637222, True], 'STL+BLK': [[-2.8266655471013893, 0.0012708748140347395, 0.34946711305539313, -0.017981836217817918, 0.00847388573599704, 0.0247270657343795, 0.19042273803553972, 0.011608139800082903, -0.008252530519854275, 0.15006853513968935, 0.0035407761137101748, 0.04734290121994013, 0.0018718670787506392, -0.8069810104936398, 0.151226442810636, 1.305210693401059, 0.08155557357620336, -0.14095107355683478, 0.0021253516297969326], True, 113480, 0.18263370222003153, 0.17684194993119548, 0.00021016560877595703, True], 'TO': [[-2.907450922699997, -0.0076506183482261785, 0.35966928559118533, -0.024365214708299814, 0.007871588429651683, 0.030396205314100446, 0.0897700846242059, 0.055384371006025036, 0.00420452812499859, -0.11182839130930058, -0.019628963791313302, -0.06742026310818686, -0.0008653450742957164, -0.44191503197133947, 0.11056780814614695, 1.3062486057115128, 0.03995890275327694, -0.16029697210749022, -0.004489438964386666], True, 113480, 0.1853152478736331, 0.17752468861565834, 0.00032038211748117065, True]}, 106: {'Winner': [[0.5693924768379821, 0.47864658434475804, 0.09737006792190381, 0.03585203362999251, 0.0027700581279771833, 0.0029955486756334166, 2.114193781256057, -0.015467277790899087, 0.038490163975141274, 0.04091513216964126, 0.007808657871018639, 0.003447086130458664, -0.0009374885489738339, 0.004226151335796575, 0.001248545388758254, -0.06299618621348146, 0.009697893285652695, -0.01015341795835822, -0.0011265059079652322], True, 7890, 0.1811360516589002, 0.15360997879401503, 0.0016466109321911701, True, 0.7425855513307985, 0.7683143219264892], 'Margin': [[7.835111465780243, 2.7113417472407657, 0.7504036085611487, 0.28880567463545875, 0.014630913206259491, 0.04823900322142095, 16.254013299464564, -0.13739097678536275, 0.026603966702375602, 0.34000618217523815, 0.0060093429146247206, 0.023190274490550233, -0.001099025351974598, 0.005648108854106811, 0.09448114820043611, -0.8212506626554531, 0.1262671463467963, -0.256969037445707, -0.08468934795468339], True, 7890, 13.968571169940356, 11.049632583794853, 0.16662143399005463, True], 'Total': [[142.43409387980455, -0.3096913281599954, 0.0415032905637178, 0.010988123697792103, 0.012565638290342357, 0.008631023397888475, 1.8824600913677727, 0.1468836597567685, 0.39412359495891214, 0.09103811797866042, 0.02272689484760992, 0.041814616594902265, 0.0417444173805046, 0.6713588000199316, 0.059911064377461146, -1.0328074279609922, -0.04164212657898137, 0.21526138341692724, 0.4505486298933172], True, 7890, 15.752854356655565, 13.186266768510054, 0.19567982185561336, True], 'PTS': [[-5.31665682163853, 0.013569557932780878, 0.1657223419291481, -0.03581062888236418, 0.004137893822735903, 0.02429391431122634, 0.19812307167624335, -0.003448954205095149, 0.15722498577448277, 0.13207536441502404, -0.08316897490256285, 0.1247258787827912, 0.0069109004832031305, -0.9558196727709897, 0.13666841597786863, 0.2977357260559929, 0.04492470014272104, -0.007672529039049944, 0.0011890552492958661], True, 113463, 0.08924051933835071, 0.08626377356088687, 0.00014944404949712833, True], '3PM': [[-2.147307795401071, 0.015263492528800179, 0.24744135711960485, -0.017180992080465644, 0.01204637596717061, 0.020131793672600925, 0.007697719449306171, 0.00012147509098007079, 0.002829427060524366, 0.06855467350272244, 0.027162833789519947, 0.05590040323326284, 0.0010499313034383053, -4.663874891597687, 0.7572567937667805, 2.4825907871147583, 0.08148075436209325, -0.38250324294938093, -0.055868448686901134], True, 113463, 0.10984487319887291, 0.10739646360802121, 0.000162250030429012, True], 'REB': [[-4.088222076426204, 0.009962277174797455, 0.08099979071583398, -0.05408326313873032, 0.0038702768850796604, 0.03310360910816024, 0.27612054872937436, 0.016695517876663242, -0.0032332919999457322, 0.09725508115073696, -0.07775497320850322, 0.08874850860384209, 0.000610737374697102, -1.4525783958056822, 0.24144272792049576, 0.9295259979373589, 0.07709389996968781, -0.03705549475596029, -0.0029167838346626034], True, 113463, 0.1215511756442154, 0.11751457248670184, 0.0001834880509484454, True], 'AST': [[-4.775737322018408, 0.0046069070683265245, 0.01736032607394088, -0.017584705002529077, 0.013868704802211872, 0.027013686601144008, 0.08731971996313954, 0.019512826022632285, -0.016266670696923943, 0.25255751888935385, -0.011558184360218975, 0.14814513677650767, 0.0031730195863992213, -1.883745627402528, 0.21989923898769279, 1.514774767207012, 0.11134944904842378, -0.11029099614245938, 0.0032363731145749765], True, 113463, 0.07656177300385558, 0.07384656459504349, 0.00015697298239980272, True], 'BLK': [[-1.9659124905154672, 0.005868193889955521, 0.47579763726884744, -0.02772795455125657, 0.0050017168841568465, 0.020189418568750648, 0.19500110393096085, -3.9561944469558545e-06, 0.01243362109967984, 0.14163230537659544, -0.020862827478607963, 0.06335519740438991, -0.00048110611290949027, -0.42719468781338016, 0.40925992004621425, 1.3457907242647151, 0.14491397286347146, -0.32739178355015974, 0.20854085052505125], True, 113463, 0.15169476280692346, 0.1486733148600755, 0.0001684179303650022, True], 'STL': [[-2.175342350437059, -0.009364776218229537, 0.5671308090523624, 0.0009730565331653271, 0.011681983933281357, 0.02285111793654615, 0.004882986272758424, 0.009634711682382979, 0.0016995817820449747, 0.04047544048488854, 0.024850465126223527, 0.08250734621266172, -0.0004910004429962909, 0.16175815497651302, 0.06931007433932689, 0.8377681819895486, 0.09221562589345055, -0.10785209125634819, 0.07603010666994311], True, 113463, 0.21921637497473062, 0.21035755136171488, 0.00041503740894712225, True], 'PRA': [[-6.49835635962587, 0.0150849916689401, -0.1260960527896088, -0.04046061355382707, -0.0027051411589690427, 0.02529783743459029, 0.30108810731216556, 0.00207138687114295, 0.0664750162382904, 0.1621542703173871, -0.15434365845358558, 0.13788963133619972, 0.006191538899800281, -0.6559934305961954, 0.10513875377791568, 0.2926732684079211, 0.04149411755587096, -0.003736296625249831, 0.002084890870520569], True, 113463, 0.06820623464640048, 0.06567433398315041, 0.00013795735814631734, True], 'DD': [[-3.2381716218429597, 0.03961479448197961, 0.5853735940614966, -0.017968037757170707, -0.0009797203322541538, 0.019080025359600915, 0.8984116747312506, 0.039758581703546014, 0.017440496063679825, 0.18323884232920395, -0.13265599303146816, 0.16625071301854255, 0.004299067491931672, 0.8466873332037385, 0.9756390761809116, -0.18291063237739663, 0.4448785900072294, -2.1577330066661298, 1.0019679675882196], True, 113463, 0.02830881359321049, 0.027999983803025697, 5.60532974473083e-05, True], 'TD': [[-11.909666047074115, 0.014569816905587046, 0.3088001515359381, 0.014907235403090238, 0.011659035493871215, 0.015255550200752086, 0.07296817290550374, 0.08091507188457253, 0.09418229887440585, 0.33616632204276586, 0.10196659932153838, 0.19162927134730448, 0.016351751706965425, 17.18642063564863, -0.19931064076190746, 9.382824378892172, 0.4761125048733254, -109.71709617126305, 16.758644653955344], True, 113463, 0.0002932242060717639, 0.00027979124064376695, 4.69512673325665e-06, True], 'PR': [[-5.48594392457811, 0.013054958349935551, 0.07245336565888053, -0.0430123062416053, -0.0038208173234558214, 0.026708467915007337, 0.27879529429009703, 0.0016092590332812524, 0.05246391220715355, 0.13092069069899012, -0.11250058809749451, 0.11176073758609623, 0.003901141946006214, -1.0296991411957621, 0.16276255562871447, 0.3147531892320331, 0.04385091258361749, -0.004514525618040031, 0.0015073939844977762], True, 113463, 0.0926492364149425, 0.08946000478556534, 0.00014549737812247817, True], 'PA': [[-6.290767119611056, 0.015249420165144823, -0.10973498631918915, -0.020881302644052864, 0.004426852450578728, 0.021929588686066048, 0.19611202314794102, -0.002008789993302285, 0.1193131727214137, 0.17546726929052806, -0.12635139869487155, 0.14678190610938446, 0.009042645356283774, -0.5741923176328734, 0.12023040864665994, 0.28348454139069507, 0.043446425875306796, -0.005385149290201764, 0.001581844172876657], True, 113463, 0.06095589348693348, 0.05881265127991793, 0.0001231893432144471, True], 'RA': [[-5.597859437052044, 0.009594827828815197, -0.08612938565371724, -0.041161296889671885, -0.0004674603943170688, 0.029623263805246113, 0.30084135500479137, 0.02805079998610426, -0.01545795221320823, 0.17627734949045162, -0.11406076793006985, 0.13927760297767847, 0.00293379786046889, -0.9323227658738037, 0.15264638587263046, 0.7240877586095628, 0.07984196016981805, -0.02185212725785952, 0.004396191507639892], True, 113463, 0.08177511893074682, 0.07891745888940056, 0.00014026420942405717, True], 'STL+BLK': [[-2.827590602566434, -0.003227540319470384, 0.4862803315594911, -0.01680717397850673, 0.008151559063487681, 0.025004824572139935, 0.16011394821113403, 0.012918925318514093, 0.002515600583485011, 0.11611056651645765, -0.010422774232654893, 0.09899185616752561, -0.0009317352011902226, -1.1263166331826235, 0.2011317576838716, 1.262093680967831, 0.0906461091086912, -0.1350812352769589, 0.008809747859909666], True, 113463, 0.1858789068017366, 0.1791397265086601, 0.00027627200316268695, True], 'TO': [[-2.57636445786485, -0.009292969579679976, 0.4907968972965622, -0.026395946586790897, 0.012150231960424153, 0.030459413679655115, 0.09431198056996307, 0.04415837411523608, 0.00696141246534195, -0.06870509200637491, -0.023426303081242567, -0.07015990026928037, 0.0005585564679253063, -0.5468527810270125, 0.12585635619580546, 1.136698466993689, 0.045243633435197106, -0.11981307928145289, -0.0038804243603126694], True, 113463, 0.20530889121197957, 0.19569594064021972, 0.00032293439204905694, True]}}
priors89={104: {'2021': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], '2022': [805, 817, 947, 763, 1185, 1877, 669, 249, 2, 838, 633, 708, 1288, 1534, 3901], '2023': [1740, 1789, 2005, 1750, 2461, 4096, 1451, 487, 11, 1821, 1371, 1531, 2742, 3344, 8417], '2024': [2814, 2822, 3165, 2805, 3843, 6405, 2424, 821, 25, 2933, 2267, 2492, 4262, 5263, 13304], '2025': [3884, 3890, 4365, 3921, 5314, 8805, 3426, 1150, 33, 4109, 3161, 3480, 5879, 7155, 18208], '2026': [5095, 5241, 5727, 5198, 6982, 11674, 4468, 1485, 50, 5353, 4118, 4589, 7738, 9383, 24055], 'future': [6589, 6860, 7183, 6610, 8935, 14986, 5740, 1894, 63, 6877, 5337, 5777, 9900, 11908, 31073]}, 105: {'2021-22': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], '2022-23': [15681, 20764, 20665, 11159, 24408, 45309, 11077, 3296, 22, 16400, 9884, 11232, 27726, 36031, 107180], '2023-24': [32434, 42496, 41616, 22980, 49947, 92125, 22806, 6613, 43, 33677, 20678, 22803, 56316, 72872, 218763], '2024-25': [50211, 64419, 63032, 35103, 76653, 139776, 35452, 10159, 77, 52105, 32357, 34860, 86086, 107484, 330708], '2025-26': [68072, 87407, 84176, 47564, 103328, 189000, 47784, 13447, 94, 70236, 44117, 46715, 116545, 142041, 443855], '2026-27': [86883, 110804, 105109, 60491, 129934, 237498, 60877, 16823, 118, 89140, 56543, 58693, 146628, 175834, 556824], 'future': [93881, 120205, 113154, 65805, 141030, 258290, 65474, 17954, 125, 95998, 61036, 63122, 159240, 190355, 605723]}, 106: {'2021-22': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], '2022-23': [12325, 15393, 20403, 10491, 22721, 47727, 9151, 3405, 35, 13704, 7654, 11567, 29766, 42568, 103945], '2023-24': [25687, 31811, 41625, 21389, 46538, 97968, 18940, 6907, 65, 28336, 15961, 23394, 60616, 87752, 213600], '2024-25': [39142, 48531, 62894, 32687, 70549, 148345, 28762, 10473, 99, 43038, 24355, 35545, 91830, 133181, 322910], '2025-26': [52633, 66033, 83684, 44160, 94751, 200160, 38565, 13978, 127, 57661, 32827, 47435, 123964, 179276, 434591], '2026-27': [66439, 83571, 105244, 55635, 119624, 253437, 48694, 17560, 156, 72705, 41523, 59549, 157504, 226184, 546587], 'future': [71721, 90680, 113539, 60168, 129780, 275848, 52363, 18780, 168, 78307, 44780, 64012, 171626, 245735, 593487]}}
levels89=[15,2,6,4,1,1,25,1,1,20,20,10,2,2]
def boxes89(db,l,s):
 rows=collections.defaultdict(dict)
 for gid,side,p,name,raw in db.execute('select game,side,player_id,name,stats from games join player_stats on game=games.id where league=? and season=?',(l,s)):
  try:
   z=json.loads(raw);m=float(z['Min'])
   if m>0:rows[gid,side][p]=(name,m,float(str(z.get('Starter')).lower() in ('true','1','1.0')),float(z.get('FGA',0))+.44*float(z.get('FTA',0)),marks83([int(float(z[k])) for k in ('PTS','REB','AST','3PM','STL','BLK','TO')]))
  except (ValueError,KeyError,TypeError):continue
 return rows
def start89():
 return collections.defaultdict(float),collections.defaultdict(list),[0]*15
def reset89(state):
 elo,hist,cnt=state
 hist.clear()
 for t in elo:elo[t]*=.6
def team89(state,d,h,o):
 elo,hist,cnt=state
 def pack(t):
  a=hist[t][-20:];n=len(a)
  def avg(j,L):return sum(v[j] for v in a[-L:])/(min(n,L)+4)
  return [elo[t]/100,avg(1,20),avg(1,5),avg(2,20),avg(2,5),avg(3,20),min(8,d-a[-1][0]) if n else 8,sum(d-r[0]<=6 for r in a),n]
 u,v=pack(h),pack(o)
 return [a-b for a,b in zip(u,v)]+[a+b for a,b in zip(u,v)]
def update89(state,d,h,o,x,y,boxes,i):
 elo,hist,cnt=state
 diff=(elo[h]-elo[o]+50)*math.log(10)/400
 change=20*(int(x>y)-sigmoid(diff))
 for t,side,score,m,sign in [(h,'H',x,x-y,1),(o,'A',y,y-x,-1)]:
  r=boxes.get((i,side),{})
  if len(r)<5 or sum(a[4][0] for a in r.values())!=score:r={}
  hist[t].append((d,max(-35,min(35,m)),x+y-155,elo[o if t==h else h]/100,r))
  for a in r.values():
   cnt[14]+=1
   for j,k in enumerate(levels89):cnt[j]+=a[4][j]>=k
 elo[h]+=change;elo[o]-=change
def players89(state,t,home,features):
 elo,hist,cnt=state
 games=hist[t][-20:]
 for p in sorted({n for r in games[-5:] for n in r[4]}):
  rows=[r[4][p] for r in games if p in r[4]]
  n=len(rows)
  if n<5:continue
  def avg(j,num):return sum(a[j] for a in rows[-num:])/min(n,num)
  x=[n,n/len(games),avg(1,20),avg(1,5),avg(1,2),avg(2,5),avg(3,5),avg(3,20),int(home),abs(features[0]),features[0]*(1 if home else -1),features[12]]
  yield p,rows[-1][0],x,list(zip(*(a[4] for a in rows)))
def target89(v,j,cnt):
 n=len(v);m=sum(v)/n;recent=sum(v[-5:])/5
 h=sum(u>=levels89[j] for u in v);base=(cnt[j]+1)/(cnt[14]+2)
 return [(h+2*base)/(n+2),math.log((h+.5)/(n-h+.5)),m,recent,m*m,sum((u-m)**2 for u in v)/n]

labs89={104:('WNBA','wnba'),105:('D1 Men','men'),106:('D1 Women','women')}
def predict89(l,k,x,base):
 model=models89[l][k]
 if not model[1]:return base
 w=model[0];v=w[0]+sum(a*b for a,b in zip(x,w[1:]))
 return v if k in ('Total','Margin') else sigmoid(v)
def project89(state,l,d,h,o):
 u=team89(state,d,h,o)
 prob=predict89(l,'Winner',u,sigmoid((100*u[0]+50)*math.log(10)/400))
 margin=predict89(l,'Margin',u,4*u[0]+2)
 total=predict89(l,'Total',u,155+u[12]/2)
 people=[]
 for t in [h,o]:
  for pid,name,x,v in players89(state,t,t==h,u):
   chances=[]
   for j,key in enumerate(stats83):
    z=target89(v[j],j,state[2]);chances.append(round(predict89(l,key,x+z,z[0]),5))
   chances[8]=min(chances[7],chances[8])
   people.append([t,pid,name,x[0],round(x[3],1),chances])
 return [prob,margin,total,sorted(people,key=lambda p:-p[4])]
def record89(c,l,ev,state,day,db=None):
 uid=str(ev['id']);start=ev['date'];h,o=nba_pair(ev)
 if ev['status']['type']['state']!='pre' or parse83(start).astimezone(east83).date()!=day:return False
 if not h or h==o or not all(t in state[0] for t in [h,o]) or monitor.pause.is_set():return False
 payload=project89(state,l,day.toordinal(),h,o)
 payload[0]=match99(db,c,l,day,h,o,payload[0])
 for v in payload[3]:v[-1]=[adjust99(l,j,p) for j,p in enumerate(v[-1])];unify103(l,v)
 now=utc83()
 if now>=parse83(start) or now.astimezone(east83).date()!=day:return False
 with c:c.execute('insert or ignore into forecasts89 values(?,?,?,?,?,?,?,?,null)',(l,uid,str(day),start,now.isoformat(),h,o,json.dumps(payload)))
 close96(c,l,uid,start,day,h,o,payload)
 return True
def grade89(db,c,l):
 for uid,h,o,day,raw in list(c.execute('select uid,h,o,day,raw from forecasts89 where league=? and result is null',(l,))):
  row=db.execute('select id,h,a,source from games where league=? and day=? and home=? and away=? and h>0 and a>0 and h!=a',(l,day,h,o)).fetchone()
  if not row or not (row[3] or '').strip() or row[3].split()[-1]!=uid:continue
  gid,x,y,_=row
  prob,m,total,players=json.loads(raw);actual={};scores=collections.defaultdict(list)
  for side,pid,z in db.execute('select side,player_id,stats from player_stats where game=?',(gid,)):
   try:
    z=json.loads(z)
    if float(z['Min'])>0:actual[h if side=='H' else o,pid]=marks83([int(float(z[k])) for k in ('PTS','REB','AST','3PM','STL','BLK','TO')])
   except (ValueError,KeyError,TypeError):continue
  eligible={t for t,s in [(h,x),(o,y)] if sum(v[0] for (team,_),v in actual.items() if team==t)==s}
  missed=0
  for t,pid,name,n,mins,ps in players:
   if t not in eligible or (t,pid) not in actual:missed+=1;continue
   for j,v in enumerate(ps):scores[stats83[j]].append((v-int(actual[t,pid][j]>=levels89[j]))**2)
  result=[int((prob>=.5)==(x>y)),(prob-int(x>y))**2,abs(m-x+y),abs(total-x-y),scores,missed]
  with c:c.execute('update forecasts89 set result=? where league=? and uid=? and result is null',(json.dumps(result),l,uid))
def cycle89(db,c,l,day):
 grade89(db,c,l)
 board,stamp,err=monitor.scoreboard(labs89[l][1],'',day.strftime('%Y%m%d'))
 if err or not stamp or abs(time.time()-stamp)>100:raise ValueError('Schedule unavailable or stale')
 ids={v[0] for v in c.execute('select uid from forecasts89 where league=? and day=?',(l,str(day)))}
 events=[ev for ev in board['events'] if ev['status']['type']['state']=='pre' and (str(ev['id']) not in ids or retry96(c,l,str(ev['id']),ev['date'])) and parse83(ev['date'])>utc83() and parse83(ev['date']).astimezone(east83).date()==day]
 if not events:return 'Schedule checked · no new pregame matchups'
 yr=day.year-int(day.month<7) if l!=104 else day.year
 s=str(yr) if l==104 else str(yr)+'-'+str(yr+1)[-2:]
 rows=list(db.execute('select day,season,id,home,away,h,a from games where league=? and day<? and h>0 and a>0 and h!=a order by day,id',(l,str(day))))
 if not rows or rows[-1][1]!=s or (day-datetime.date.fromisoformat(rows[-1][0])).days>7:return 'Archive stale or season missing. Sync before forecasting.'
 state=start89()
 for season,group in itertools.groupby(rows,key=lambda r:r[1]):
  reset89(state);boxes=boxes89(db,l,season) if season==s else {}
  for date,_,gid,h,o,x,y in group:update89(state,datetime.date.fromisoformat(date).toordinal(),h,o,x,y,boxes,gid)
 # Rebuild the league prior from historical player counts stored at training time.
 for j,v in enumerate(priors89[l].get(s,priors89[l]['future'])):state[2][j]+=v
 saved=sum(record89(c,l,ev,state,day,db) for ev in events)
 return f'{saved} new forecasts · {len(events)-saved} unresolved or past tipoff'
team90=[{'weights': [], 'choice': 0, 'errors': [0.24685550096270176, 0.244889652387186, 0.2442555640765218, 0.24374263689406134], 'wins': [0.5502463054187192, 0.5640394088669951, 0.5620689655172414, 0.5591133004926109], 'n': 2030}, {'weights': [0.4273193366946537, 0.3427207277397841, 0.08995268406290867, -0.017433093619079475, -0.2349983232764071, -0.019591148435443215, 0.013300951172537231, -0.08247047571476918, -0.4126276752890351, 0.061510621251972236, 0.037770847311743246, -0.006408232396107215, 0.12378255412196788, 0.11005956310726744, -0.6123672505197724, 0.18606969124006972, 0.058122624851114635, -0.03004179499416656, 0.003971943408284051, -0.03699973771470911, -0.04838084991471499, -0.058234601459616765, 0.004151873298153023, 0.01704007495886269, 0.02613459376769764, -0.37258499122683897, -0.2719906495976511, -0.007089178672717965, -0.02009924000577975, 0.01889386721034118, -0.028924578397010972, 0.16437403497222122, 0.3068527748678441, -0.002221225044828275, 0.003157616833120126], 'choice': 2, 'errors': [2.1569702740139727, 2.1271670949838097, 2.1154514605547323, 2.1121721998515923], 'wins': [], 'n': 2030}, {'weights': [], 'choice': 0, 'errors': [1.8469144264104755, 1.8575182616021257, 1.848099682521109, 1.850173315633773], 'wins': [], 'n': 2030}, {'weights': [-2.3582986845755216, 0.006762332590063764, -0.04179594890118162, 0.001570333927907213, 0.008770761952039482, 0.401090643176322, 0.5839113946118062, 0.08762911694987488, 0.05313544448322059, 0.6009120954267744, 0.16155229119454118, 0.3282606150758929, 0.06845841334957235, -1.6549834454082115, 0.5666962354273706], 'choice': 3, 'errors': [0.13006593316299894, 0.12481191435888993, 0.1248360640708341, 0.12487586556656492], 'wins': [0.8372941008608527, 0.8425733627154113, 0.8431599473659178, 0.8430648255307006], 'n': 63077}, {'weights': [-3.2035253225005835, 0.001608977437757069, 0.03633573058087433, 0.008873524324755853, 0.01388555044322815, 0.17610814620686702, 0.5914811942959842, 0.09629865616471375, 0.08366595813613621, 0.8041460888392357, -0.03335135359156448, 0.16433556094240395, 0.051652454761771736, -0.24127850523854436, 0.18284781602199288], 'choice': 3, 'errors': [0.1813635722362074, 0.17446434822764073, 0.17445581499225257, 0.17445902383869313], 'wins': [0.7440905559871268, 0.7537137149832744, 0.7536978613440716, 0.7538088368184916], 'n': 63077}, {'weights': [-2.832971661951688, 0.0026392726619095383, 0.00038102397265437905, 0.008705876766816901, 0.015953318535632303, 0.31028971754681917, 0.5056728114893374, 0.10725181053896998, 0.0811392744169652, 1.4777941510457901, -0.1440818099813119, 0.5056728114893374, 0.04182396752241916, -0.31760381221268646, 0.16828718417026992], 'choice': 3, 'errors': [0.2139163565923715, 0.2082748744377916, 0.20829395472765283, 0.2083599595430861], 'wins': [0.6666138212026571, 0.6783455142127875, 0.6789162452240912, 0.6786467333576423], 'n': 63077}, {'weights': [-4.345748172383115, 0.005720739936163001, 0.007857716594207973, 0.019692588922062375, 0.008537780671284962, 0.35658133743870823, 1.1209211425332009, 0.15171221300893156, 0.12905323993443166, -1.3403883984066307, 0.16385943549343834, 1.1209211425332009, 0.06098473089743765, -0.6238579520630776, 0.048052576673571816], 'choice': 3, 'errors': [0.08296926937424902, 0.07823783181243255, 0.07828006817836729, 0.07827775088014964], 'wins': [0.9050684084531604, 0.9069232842398973, 0.9069708451575059, 0.9069708451575059], 'n': 63077}, {'weights': [-2.35226921443718, 0.0004355417725479058, -0.027143117874486193, 0.026778133793677737, 0.020760700676309442, 0.3950604886654434, 0.5131314529211102, 0.08325523469280639, 0.0401658736428942, 0.43504710992545037, 0.008923821725831858, 0.3950604886654434, 0.07323161399245348, -0.056771448215331484, 0.03377688627971663], 'choice': 1, 'errors': [0.21958105646952183, 0.21423619426936746, 0.21424097520830132, 0.2143013014907584], 'wins': [0.6521077413320228, 0.6640296780125878, 0.6636491906717187, 0.6639028488989648], 'n': 63077}, {'weights': [-3.0667716047042815, -0.00024756273109085105, -0.030070010914271597, 0.02559208253258857, 0.02015385398515933, 0.5713283595676508, 0.4963361812927579, 0.0760629835994777, 0.032646579496073164, -0.9971742768570815, 0.21649397702287584, 0.5713283595676508, 0.08541279992417214, -0.10222258508698528, 0.016666538531267983], 'choice': 1, 'errors': [0.15588583909360024, 0.15115984917725528, 0.1511576465448294, 0.1512195343895269], 'wins': [0.779983195142445, 0.7869587963917117, 0.7865783090508426, 0.7862295289883793], 'n': 63077}, {'weights': [-4.540448740792081, 0.002630994037442397, -0.04183545714427905, 0.032767156989216444, 0.020219156400631034, 0.7536837591912319, 0.4145415700200277, 0.12125815287132344, 0.06800250782588381, -1.3830827509287225, 0.1686129900238409, 0.7536837591912319, 0.07862892316963609, -0.12296095272208737, -0.008086361584294991], 'choice': 2, 'errors': [0.08788732635841409, 0.08317044622447911, 0.08321835599680545, 0.0832426272082136], 'wins': [0.893733056423102, 0.8968245160676633, 0.8968562233460691, 0.8968403697068662], 'n': 63077}, {'weights': [-1.7296108910619639, 0.007049178638065116, -0.014048461102770884, -0.001009308535189096, 0.003973290951964292, -0.021186397859207395, -0.022167045126515825, 0.07357598221223954, -0.08223147815899001, -1.475618197290044, 0.3212611646162971, 1.4815742381205588, 0.23599286442273443, -0.18153608196115778, 0.005297222134811886], 'choice': 3, 'errors': [0.16750108807406358, 0.16349635523326386, 0.16346089780822853, 0.16347727246831226], 'wins': [0.7523978629294354, 0.7611490717694247, 0.7613393154398592, 0.761228339965439], 'n': 63077}, {'weights': [-3.177563979384666, -0.0010934617900732577, 0.021438259854693803, 0.046375658660906725, 0.017837830422506338, -0.1388776278531984, -0.4284005266083709, -0.06247342770801418, -0.05077429506323539, -0.9469095277507421, 0.2061220056096117, 1.6818195109712109, 0.07288779534726571, -0.26371159993055515, -0.0017740091033283522], 'choice': 3, 'errors': [0.13818333395336682, 0.1331612855867769, 0.13327618950467426, 0.13322488917851136], 'wins': [0.8062051143840069, 0.8119282781362461, 0.8111831570937109, 0.8109294988664648], 'n': 63077}, {'weights': [1.8974180418012114, -0.0038305148439021063, -0.007350629724142796, -0.02513003305291207, -0.007997701082413952, 0.0, 0.0, -0.1313187545204333, -0.17768636821189382, 0.5282738968464784, 0.022097826937803912, 0.024942028081412413, 0.02969251926677687, 0.0002039808791397073, 0.0008411998124678404], 'choice': 2, 'errors': [0.19436036901302817, 0.18510600824059162, 0.18531498382865957, 0.18612682115179527], 'wins': [0.7339302846178446, 0.748001279181324, 0.748001279181324, 0.748001279181324], 'n': 3127}, {'weights': [-0.3246785159069824, -0.002451530406674177, -0.0012676001549839673, -0.025514181991764518, 0.0009897038464265454, 0.0, 0.0, -0.14007995400834541, -0.25082005101954863, 0.03629224663886887, -0.000580572893107354, 0.03187883948975009, 0.04244805959669482, 0.00032888043224472816, -0.0006882561495063654], 'choice': 2, 'errors': [0.2574083982802164, 0.24326463547087163, 0.24428040335363244, 0.24754306120911995], 'wins': [0.532459226095299, 0.5692356891589383, 0.5682763031659738, 0.5481291973137192], 'n': 3127}, {'weights': [-2.4078529187437834, -0.009730939784948, 0.012188505971918529, -0.028795960838329034, 0.006679731686553565, 0.0, 0.0, -0.07652006047381425, -0.21062512968486174, -0.5316409663934974, -0.04155965149326919, 0.010656401327147704, 0.055928443689760764, 0.0003123617402804844, 0.0027492624212328686], 'choice': 1, 'errors': [0.17637194605018075, 0.16231565340632717, 0.16354585218514422, 0.16622168300656148], 'wins': [0.7643108410617205, 0.7895746722097857, 0.7898944675407739, 0.7879756955548449], 'n': 3127}]
def season90(state):
 elo,hist=state
 hist.clear()
 for t in elo:elo[t]*=.65
def x90(state,d,h,o):
 elo,hist=state
 def team(t):
  a=hist[t][-30:]
  return [elo[t]/100,min(6,d-a[-1][0]) if a else 6,sum(d-x[0]<=6 for x in a),int(bool(a and d-a[-1][0]==1)),len(a)]+[sum(x[k] for x in a[-n:])/(min(len(a),n)+5) for n in (6,30) for k in range(1,7)]
 u,v=team(h),team(o)
 return [a-b for a,b in zip(u,v)]+[a+b for a,b in zip(u,v)]
def update90(state,d,h,o,x,y,s,t):
 elo,hist=state
 delta=18*(int(x>y)-sigmoid((elo[h]-elo[o]+35)*math.log(10)/400))
 for a,b,f,g,r,z in [(h,o,x,y,s,t),(o,h,y,x,t,s)]:
  hist[a].append((d,f-g,f+g-6,int(f>g)-.5,elo[b]/100,r-z,r+z-60))
 elo[h]+=delta;elo[o]-=delta
def forecast90(state,d,h,o):
 x=x90(state,d,h,o);out=[]
 for k,base in enumerate([sigmoid((x[0]*100+35)*math.log(10)/400),.18+x[0]*.5,6+x[29]/2]):
  w=team90[k]['weights']
  if w:
   v=w[0]+sum(u*j for u,j in zip(w[1:],x));base=sigmoid(v) if not k else v
  out.append(base)
 return out
targets90=[('Goals',1),('Assists',1),('Points',1),('Points',2),('Shots',2),('Shots',3),('Shots',4),('Hits',2),('Blocks',2),('Saves',20),('Saves',25),('Saves',30)]
def rates90(rows,j):
 vals=[v[1][j] for v in rows];n=len(vals);cut=targets90[j][1];hits=sum(v>=cut for v in vals)
 avg=sum(vals)/n
 return [(hits+1)/(n+2),math.log((hits+.5)/(n-hits+.5)),avg,sum(vals[-5:])/5,avg*avg,sum((v-avg)**2 for v in vals)/n]
def role90(rows):
 n=len(rows);m=[r[0] for r in rows]
 return [n,sum(m)/n,sum(m[-5:])/5,m[-1],sum(r[1][4] for r in rows)/n,sum(r[1][2] for r in rows)/n]
def count90(m,g,a,s,h,b,v):
 return m,(g,a,g+a,g+a,s,s,s,h,b,v,v,v)
def profiles90(log,t):
 recent={pid for r in log[t][-5:] for pid in r}
 for pid in sorted(recent):
  rows=[r[pid] for r in log[t][-25:] if pid in r]
  if len(rows)>=5:yield pid,rows,role90(rows)
def line90(z):
 m,s=map(int,z['toi'].split(':'))
 if m+s==0:return None
 goalie='saves' in z or 'shotsAgainst' in z or z.get('position')=='G'
 if goalie and str(z.get('starter')).lower()!='true':return None
 args=[0]*6
 for i,k in enumerate(('goals','assists','sog','hits','blockedShots','saves')):
  if (i==5)==goalie:args[i]=int(z[k])
 return goalie,count90(m+s/60,*args)
def parts90(db,gid):
 for side,pid,name,raw in db.execute('select side,player_id,name,stats from player_stats where game=?',(gid,)):
  try:row=line90(json.loads(raw))
  except (ValueError,TypeError,KeyError):continue
  if row:yield side,str(pid),name,row[0],row[1]
def past90(db,day):
 state=collections.defaultdict(float),collections.defaultdict(list)
 log=collections.defaultdict(list);names={}
 rows=list(db.execute('select season,day,id,home,away,h,a from games where league=107 and day<? and h!=a order by day,id',(str(day),)))
 if not rows or (day-datetime.date.fromisoformat(rows[-1][1])).days>7:raise ValueError('Sync NHL results first')
 if int(rows[-1][0])!=day.year-int(day.month<7):raise ValueError('Waiting for this season')
 for season,group in itertools.groupby(rows,key=lambda r:r[0]):
  season90(state);log.clear()
  for _,date,i,h,o,x,y in group:
   shots={side:json.loads(raw).get('Shots') for side,raw in db.execute('select side,stats from team_stats where game=?',(i,))}
   update90(state,datetime.date.fromisoformat(date).toordinal(),h,o,x,y,*[int(shots.get(k) or 30) for k in ('H','A')])
   if season==rows[-1][0]:
    a={'H':{},'A':{}}
    for side,pid,name,gk,z in parts90(db,i):a[side][pid]=z;names[pid]=(name,gk)
    log[h].append(a['H']);log[o].append(a['A'])
 return state,log,names
def lines90(bundle,day,h,o):
 state,log,names=bundle
 x=x90(state,day.toordinal(),h,o)
 p,m,t=forecast90(state,day.toordinal(),h,o);players=[]
 for side,team in [('H',h),('A',o)]:
  for pid,rows,role in profiles90(log,team):
   name,gk=names[pid];pred=[];last={}
   for j in (range(9,12) if gk else range(9)):
    label,limit=targets90[j];z=rates90(rows,j);w=team90[j+3]['weights']
    vec=role+[int(team==h),x[0]*(1 if team==h else -1)]+z
    v=sigmoid(w[0]+sum(r*s for r,s in zip(w[1:],vec))) if w else z[0]
    last[label]=min(last.get(label,1),v);pred.append([j,last[label]])
   players.append([side,pid,name,gk,len(rows),role[2],pred])
 return [p,m,t,sorted(players,key=lambda v:-v[5])]
def settle90(db,c):
 for uid,d,h,o,raw in list(c.execute('select uid,day,h,o,raw from forecasts89 where league=107 and result is null')):
  row=db.execute('select id,h,a from games where league=107 and day=? and home=? and away=? and source=? and h!=a',(d,h,o,'NHL '+uid)).fetchone()
  if not row:continue
  i,x,y=row;p,m,t,players=json.loads(raw);scores=collections.defaultdict(list)
  actual={(s,pid,gk):z[1] for s,pid,n,gk,z in parts90(db,i)}
  if players and any(sum(s==v for s,_,_ in actual)<16 for v in ('H','A')):continue
  missed=0
  for s,pid,n,gk,_,_,ps in players:
   obs=actual.get((s,pid,gk))
   if obs is None:missed+=1;continue
   for j,v in ps:scores[str(j)].append((v-int(obs[j]>=targets90[j][1]))**2)
  result=[int((p>=.5)==(x>y)),(p-int(x>y))**2,abs(m-x+y),abs(t-x-y),scores,missed]
  with c:c.execute('update forecasts89 set result=? where league=107 and uid=? and result is null',(json.dumps(result),uid))
def cycle90(db,c,day):
 settle90(db,c)
 with urllib.request.urlopen(urllib.request.Request('https://api-web.nhle.com/v1/schedule/'+str(day),headers={'User-Agent':'MatchAtlas/8.5 (+https://github.com/dennisrojas-disports/match-atlas)','Accept':'application/json'}),timeout=10) as resp:
  data=json.loads(resp.read(3000000))
 events=next(b['games'] for b in data['gameWeek'] if b['date']==str(day))
 bundle=None;miss=0;added=0
 for g in events:
  if g['gameType'] not in (2,3) or g['gameState'] not in ('FUT','PRE') or g.get('gameScheduleState')!='OK':continue
  uid=str(g['id']);start=g['startTimeUTC']
  if parse83(start)<=utc83() or not retry96(c,107,uid,start) and c.execute('select 1 from forecasts89 where league=107 and uid=?',(uid,)).fetchone():continue
  if bundle is None:bundle=past90(db,day)
  h,o=[g[k]['abbrev'] for k in ('homeTeam','awayTeam')]
  if min(len(bundle[1][k]) for k in (h,o))<5:miss+=1;continue
  raw=lines90(bundle,day,h,o)
  raw[0]=match99(db,c,107,day,h,o,raw[0])
  for v in raw[3]:v[-1]=[[j,adjust99(107,j,p)] for j,p in v[-1]];unify103(107,v)
  now=utc83()
  if now<parse83(start) and today83()==day and not monitor.pause.is_set():
   with c:c.execute('insert or ignore into forecasts89 values(107,?,?,?,?,?,?,?,null)',(uid,str(day),start,now.isoformat(),h,o,json.dumps(raw)))
   close96(c,107,uid,start,day,h,o,raw)
   added+=1
 return f'Schedule checked · {added} new · {miss} with insufficient history'
def panel90(db,c):
 day=str(today83());row=c.execute('select stamp,message from checks89 where league=107').fetchone()
 out='<small>Match Atlas · Hockey</small><h1>NHL Lab</h1><a href="?l=107">Archive and sync</a><p>'+('Automatic checks paused' if off83.exists() else e(row[1])+' · '+e(row[0][:16])+' UTC' if row else 'Waiting for schedule check')+'</p>'
 out+='<p>First pregame forecast locked before puck drop. Includes overtime and shootout decisions. Skaters must play and goalies must start for grading. Lineups and injuries are unverified. Estimates use up to 25 recent team games and require five qualifying appearances.</p>'
 games=list(c.execute('select start,h,o,raw,stamp from forecasts89 where league=107 and day=? order by start',(day,)))
 out+=f'<h2>{day} · {len(games)} saved</h2>'
 if not games:out+='<p>No eligible pregame forecasts saved today. Automatic monitoring checks the schedule every five minutes while Atlas is running.</p>'
 def label(j):return targets90[j][0]+' '+str(targets90[j][1])+'+'
 for start,h,o,raw,stamp in games:
  p,m,t,players=json.loads(raw)
  out+=f'<article><small>{e(labclock(start))} · saved {e(labclock(stamp))}</small><h3>{e(o)} at {e(h)}</h3>'+table(['Team','Win estimate','Projected goals'],[[e(o),f'{1-p:.1%}',f'{(t-m)/2:.1f}'],[e(h),f'{p:.1%}',f'{(t+m)/2:.1f}']])+f'<p>Total {t:.2f} · Home margin {m:+.2f} · Independent estimates</p>'
  for side,team in [('A',o),('H',h)]:
   subset=[z for z in players if z[0]==side]
   out+='<details><summary>'+e(team)+' · '+str(len(subset))+' players</summary>'
   for _,pid,name,gk,n,mins,ps in subset:
    out+='<details><summary>'+e(name)+(' · If starting' if gk else '')+f' · {n} games · {mins:.1f} recent minutes</summary>'+table(['Target','Estimated chance'],[[label(j),f'{v:.1%}'] for j,v in ps])+'</details>'
   out+='</details>'
  out+='</article>'
 finals=[json.loads(r) for r, in c.execute('select result from forecasts89 where league=107 and result is not null')]
 pending=c.execute('select count(*) from forecasts89 where league=107 and result is null and day<?',(day,)).fetchone()[0]
 out+=f'<h2>Forward results · {len(finals)} graded · {pending} earlier games pending</h2>'
 if finals:
  out+=f'<p>Winner accuracy {mean(v[0] for v in finals):.1%} · Brier {mean(v[1] for v in finals):.4f} · Margin error {mean(v[2] for v in finals):.2f} · Total error {mean(v[3] for v in finals):.2f} · {sum(v[5] for v in finals)} players excluded</p>'
  rows=[]
  for j in range(12):
   a=[x for v in finals for x in v[4].get(str(j),[])]
   if a:rows.append([label(j),len(a),f'{mean(a):.5f}' if a else '—'])
  out+=table(['Target','Graded','Brier'],rows)
 out+='<h2>Historical model selection</h2><p>7,629 SportsDataverse results checked against NHL club schedules. Four seasons before July 2025, then 2,030 evaluation games through Dec 29, 2026. Windows refer to training labels. Earlier games can still inform rolling ratings. The evaluation helped select models. Future results are tracked separately.</p>'
 out+=table(['Winner model','Accuracy','Brier'],[[k,f'{v:.2%}',f'{u:.5f}'] for k,v,u in zip(['Elo · active','1 season','2 seasons','4 seasons'],team90[0]['wins'],team90[0]['errors'])])
 out+='<details><summary>Game and player model comparisons</summary><p>Lower is better. Margin and total use absolute error in goals. Other rows use probability error (Brier). Three training windows competed on 2024–25. The longest then expanded from three to four seasons. Retained baseline if the selected model did not clear a two-standard-error check grouped by date. Player samples count eligible appearances.</p>'
 return out+table(['Market','Sample','Base','1 year','2 years','4 years','Active'],[[k,r['n'],*[f'{v:.5f}' for v in r['errors']],['Base','1 year','2 years','4 years'][r['choice']]] for k,r in zip(['Winner','Margin','Total']+[label(j) for j in range(12)],team90)])+'</details>'

weights91={100: [[[], 522, 0.2253342169144833, 0.22255833719611146, 0.6206896551724138, 0.6513409961685823, [0.04456347682869721, 0.2956499251060039, 0.03051202852664564, 0.41756358433467944, 0.002440329225297144, 0.0019109562936876754, 0.08503822740132679, 0.5077787399838195, 0.03785463242868149, 0.03330070267703593, 0.6715614837748981, 0.04964073351925509, 0.05420973887956988, -0.0073664597370714105, 0.00962010710441028, 0.008042498889636176, -0.0027505732738638323, -0.6913463451159795, 0.3240784518378187, -0.005741000030889984, -0.012283127561757185, 0.44742070819812135, -0.3660026337314478, 0.25704880078796444, 0.0]], [[], 525, 10.100607539538121, 9.918272680444941, 0.015238095238095238, 0.017142857142857144, [1.4106366448343444, 1.3084265754796485, 0.15690343463315348, 4.258369721876847, 0.09431261606173663, 0.020738716510539705, -0.9488644975815447, 3.772468585802841, 0.3511880354034361, 0.1464855637648062, 3.852420557605847, 1.6391428369868029, -0.3150913272738582, -0.0693808824425238, 0.07132934151340597, 0.13216060427508936, -0.030024491291805046, -1.8265547142480603, 0.5384977248839767, -0.035423073588318504, -0.04150883095828543, -1.630510628462381, -0.7215205380060595, 1.5700754087786095, 0.0]], [[], 525, 10.826817042606514, 11.049147247505312, 0.0, 0.0, [47.899707753874694, -0.1723839015659306, 0.06476102990138913, 0.6314427510992306, 0.03878964602608442, 0.09534274142952594, -1.3602885245553717, 0.1303872930246619, 0.0750598424126248, -0.02290230266765625, 1.3140791002881904, -0.3520004328406354, 0.27328396652392645, -0.12551770726313752, -0.03417915374812842, 0.08396882070286901, 0.1581547410059906, 0.41451577407634316, 1.2095057485904057, 0.07473161764271678, 0.18245482444445946, 0.2332877937979852, 0.7607715768499774, 0.3745151654736325, 0.0]], [[-2.0764720768174056, 0.4715659536121802, -0.0008166634974698278, -0.007115584876277703, 0.3839991879689185, -0.0009219006674465096, 0.011940771028648106, 0.005349936097377626, 0.00143411411930825, 0.00017763999273678446, 2.633984381254457e-05, 0.20043956014741635, 0.09644148228635947, 0.014978579560867813, 0.0], 763, 0.23639361338793757, 0.2273641060463874, 0.6186107470511141, 0.6225425950196593, [-2.0764720768174056, 0.4715659536121802, -0.0008166634974698278, -0.007115584876277703, 0.3839991879689185, -0.0009219006674465096, 0.011940771028648106, 0.005349936097377626, 0.00143411411930825, 0.00017763999273678446, 2.633984381254457e-05, 0.20043956014741635, 0.09644148228635947, 0.014978579560867813, 0.0]], [[-2.9380794204952703, 0.3269121864860082, 0.0046315928418546185, 0.007162213337980348, 0.49158211729535944, -0.0008808483092759317, 0.008337697908304468, 0.005336565864883232, 0.0015518181020657232, -0.0005021292806600008, 7.226277631610524e-06, 0.16163932533709757, 0.1739346586399416, 0.02124488623165203, 0.0], 763, 0.2322077559645112, 0.22201647455121945, 0.6238532110091743, 0.6435124508519003, [-2.9380794204952703, 0.3269121864860082, 0.0046315928418546185, 0.007162213337980348, 0.49158211729535944, -0.0008808483092759317, 0.008337697908304468, 0.005336565864883232, 0.0015518181020657232, -0.0005021292806600008, 7.226277631610524e-06, 0.16163932533709757, 0.1739346586399416, 0.02124488623165203, 0.0]], [[-2.180428678897677, 0.8428534499037705, -0.035212574120598014, 0.012994058449463455, 0.35408520098015134, 0.0038052667999378276, 0.012589201261153149, 0.16013291917494707, 0.08833086756758148, 0.03239740280377392, 0.09107384555559418, 0.2464301631673114, 0.18342262608578372, 0.007881188240909305, 0.0], 763, 0.25177178512924214, 0.23597618678000679, 0.564875491480996, 0.5753604193971167, [-2.180428678897677, 0.8428534499037705, -0.035212574120598014, 0.012994058449463455, 0.35408520098015134, 0.0038052667999378276, 0.012589201261153149, 0.16013291917494707, 0.08833086756758148, 0.03239740280377392, 0.09107384555559418, 0.2464301631673114, 0.18342262608578372, 0.007881188240909305, 0.0]], [[-2.653745983000538, -0.38331979056867904, 0.14102778016806555, -0.023626763002209405, 0.4450584951941318, 0.08335314107440209, 0.022897440156771306, 0.00757122259735291, 0.00876743113977142, 0.0025191351123340106, 0.00010627702949555296, 0.0668659269477062, 0.1373362382600463, -0.0023133146577868674, 0.0], 1682, 0.1934904164322863, 0.1825984039565887, 0.7086801426872771, 0.7312722948870393, [-2.653745983000538, -0.38331979056867904, 0.14102778016806555, -0.023626763002209405, 0.4450584951941318, 0.08335314107440209, 0.022897440156771306, 0.00757122259735291, 0.00876743113977142, 0.0025191351123340106, 0.00010627702949555296, 0.0668659269477062, 0.1373362382600463, -0.0023133146577868674, 0.0]], [[-3.623897768009013, -0.6340967037086057, 0.16658998135241332, -0.01011632547564561, 0.3736210079434139, 0.06818439135411707, 0.036853338095757825, 0.007677166115599967, 0.008098642806197386, 0.00357324115371145, 4.637778629834941e-05, -0.012145621509414227, 0.14605290163442283, -0.011477754175427034, 0.0], 1682, 0.1358938052102401, 0.12846219721593027, 0.8097502972651606, 0.8186682520808561, [-3.623897768009013, -0.6340967037086057, 0.16658998135241332, -0.01011632547564561, 0.3736210079434139, 0.06818439135411707, 0.036853338095757825, 0.007677166115599967, 0.008098642806197386, 0.00357324115371145, 4.637778629834941e-05, -0.012145621509414227, 0.14605290163442283, -0.011477754175427034, 0.0]], [[-2.605631834315639, 0.37173271632805444, 0.14716080496238343, -0.0005869792359904854, 0.26498776637518806, 0.17246918450988188, 0.057836841451866516, 0.009506905701551462, 0.00013600197892583464, 0.0022021356371956903, 9.91537097979562e-05, 0.09729029703229818, -0.018741508953906864, -1.3981800956838227e-05, 0.0], 4515, 0.19484481495510747, 0.18686583912693736, 0.7007751937984497, 0.7193798449612403, [-2.605631834315639, 0.37173271632805444, 0.14716080496238343, -0.0005869792359904854, 0.26498776637518806, 0.17246918450988188, 0.057836841451866516, 0.009506905701551462, 0.00013600197892583464, 0.0022021356371956903, 9.91537097979562e-05, 0.09729029703229818, -0.018741508953906864, -1.3981800956838227e-05, 0.0]], [[-2.905050730213272, -1.24636584345329, 0.30268966054889357, -0.0013250719385178148, 0.20668423916344106, 0.1888568889162222, 0.03454167429848517, 0.01871121877466268, -0.0014634610268816608, 0.002204881233499881, 6.438174716638313e-05, 0.05740527607464079, -0.02765193350695747, 0.00552816616364853, 0.0], 4515, 0.14351773808922538, 0.13385075405545846, 0.8024363233665559, 0.8155038759689922, [-2.905050730213272, -1.24636584345329, 0.30268966054889357, -0.0013250719385178148, 0.20668423916344106, 0.1888568889162222, 0.03454167429848517, 0.01871121877466268, -0.0014634610268816608, 0.002204881233499881, 6.438174716638313e-05, 0.05740527607464079, -0.02765193350695747, 0.00552816616364853, 0.0]], [[-2.9237177820812237, -0.1137943743656086, 0.10786350018293545, 0.025080293390305018, 0.2613281070457212, 0.19890970787334022, 0.03263259692799232, 0.19068581550194785, 0.04752950434635405, 0.031759148279804805, 0.00013877148390997927, 0.11025264100335652, -0.023294627337764672, 0.0014637448951521559, 0.0], 4515, 0.19368991913154768, 0.18703493590202566, 0.6970099667774087, 0.7142857142857143, [-2.9237177820812237, -0.1137943743656086, 0.10786350018293545, 0.025080293390305018, 0.2613281070457212, 0.19890970787334022, 0.03263259692799232, 0.19068581550194785, 0.04752950434635405, 0.031759148279804805, 0.00013877148390997927, 0.11025264100335652, -0.023294627337764672, 0.0014637448951521559, 0.0]]], 101: [[[0.24598889068703045, 0.4524342793748591, 0.010101946085475525, 0.03311942954749421, 0.048749118523534724, 0.010294562427033426, 0.22604871556229753, -0.3797432174026022, 0.04445067362497766, -0.006634874537818812, 1.6689074366978436, -0.34229137285997957, -0.01804591136951176, 0.015294811917832251, -0.005644072377672871, -0.00720047089876525, -0.0037879765676823458, 0.3123858617580784, 0.4922184410402334, 0.0009880034435191456, 0.002515425314450659, -0.09903257501633488, 0.12192611803932589, -0.5693647488484216, 1.4732005786259517], 1866, 0.1847259526708286, 0.16582882084891543, 0.7293676312968917, 0.7508038585209004, [0.24598889068703045, 0.4524342793748591, 0.010101946085475525, 0.03311942954749421, 0.048749118523534724, 0.010294562427033426, 0.22604871556229753, -0.3797432174026022, 0.04445067362497766, -0.006634874537818812, 1.6689074366978436, -0.34229137285997957, -0.01804591136951176, 0.015294811917832251, -0.005644072377672871, -0.00720047089876525, -0.0037879765676823458, 0.3123858617580784, 0.4922184410402334, 0.0009880034435191456, 0.002515425314450659, -0.09903257501633488, 0.12192611803932589, -0.5693647488484216, 1.4732005786259517]], [[4.484607901656997, 4.163298257166949, 0.05482592500823828, -0.007967950223591678, 0.39153414802737424, 0.06992107756859776, 1.8425642955256274, -2.4194195602604562, 0.46782625581957893, 0.0038964298246600437, 19.134598784098156, -3.561185900328778, 0.09277900986916832, 0.09991951964241079, -0.10430530675192409, -0.07885214628205048, 0.04016442766413372, 2.8607245237106183, 4.487533877759622, 0.020583823934595173, -0.015542227963474407, -0.13801048212749065, -0.44302674522255553, -5.0075599928936, 16.692045649344454], 1866, 15.260765699209081, 12.861425202398356, 0.01232583065380493, 0.010718113612004287, [4.484607901656997, 4.163298257166949, 0.05482592500823828, -0.007967950223591678, 0.39153414802737424, 0.06992107756859776, 1.8425642955256274, -2.4194195602604562, 0.46782625581957893, 0.0038964298246600437, 19.134598784098156, -3.561185900328778, 0.09277900986916832, 0.09991951964241079, -0.10430530675192409, -0.07885214628205048, 0.04016442766413372, 2.8607245237106183, 4.487533877759622, 0.020583823934595173, -0.015542227963474407, -0.13801048212749065, -0.44302674522255553, -5.0075599928936, 16.692045649344454]], [[], 1866, 12.805092795983125, 12.635736150695633, 0.0, 0.0, [54.583942193514304, 0.5389535241712949, 0.0003116820790793065, 0.013683661566944534, 0.0054535197116098244, 0.08785274190259039, 0.5001274737922617, -2.627857107423672, 0.009424302163592725, -0.013655784595694784, -0.06862541579576276, 0.7124353783684427, 0.5359438587749309, -0.046326308350796826, -0.055986437796712786, 0.0198599539810808, 0.24219245596991243, 0.20909604957695782, 1.5193672070713968, -0.02825097582584871, 0.3821752262114936, -0.8229402005366662, -2.355738201187052, -0.6802731354508287, 1.666722996942756]], [[-2.0667098144284655, -0.138000163209478, 0.124978680971379, -0.036531658859532024, 0.26116297516911735, 0.027727027641414437, 0.0005653238033961648, 0.003707871261298071, 0.001162072391682471, 0.0014378229160984667, 1.6650655676184254e-05, 0.08467968776651795, 0.2427919023047764, 0.018164725991998053, -0.032517248494173354], 2437, 0.226657319706057, 0.21560375363244166, 0.6347968814115716, 0.6643414033647927, [-2.0667098144284655, -0.138000163209478, 0.124978680971379, -0.036531658859532024, 0.26116297516911735, 0.027727027641414437, 0.0005653238033961648, 0.003707871261298071, 0.001162072391682471, 0.0014378229160984667, 1.6650655676184254e-05, 0.08467968776651795, 0.2427919023047764, 0.018164725991998053, -0.032517248494173354]], [[-2.8000947677327654, 0.307319686948131, 0.09555767889806768, -0.04930648332703954, 0.2840324360124644, 0.028273024366410958, 0.003487912844987792, 0.0028733240089716472, 0.0009232537642336578, 0.0007339167614736856, 8.575613186029208e-06, 0.14246466515373116, 0.2647533730439848, 0.02939460379962873, 0.1489687948707499], 2437, 0.20811500283618775, 0.19383288183906502, 0.6590069757899056, 0.7053754616331556, [-2.8000947677327654, 0.307319686948131, 0.09555767889806768, -0.04930648332703954, 0.2840324360124644, 0.028273024366410958, 0.003487912844987792, 0.0028733240089716472, 0.0009232537642336578, 0.0007339167614736856, 8.575613186029208e-06, 0.14246466515373116, 0.2647533730439848, 0.02939460379962873, 0.1489687948707499]], [[-1.8848592685786896, -2.065504714404923, 0.45269087416213855, 0.02596683723175778, 0.17114544547823135, -0.02735213808461123, 0.021844764011001463, 0.6608006803831677, 0.41627842418711314, 0.013801273295201973, 0.1811419742825308, -0.04697647822446413, 0.28193369427757636, 0.011437106518659963, 0.43206468243126334], 2437, 0.07937246264913102, 0.05841092373374698, 0.9117767747230201, 0.933935166187936, [-1.8848592685786896, -2.065504714404923, 0.45269087416213855, 0.02596683723175778, 0.17114544547823135, -0.02735213808461123, 0.021844764011001463, 0.6608006803831677, 0.41627842418711314, 0.013801273295201973, 0.1811419742825308, -0.04697647822446413, 0.28193369427757636, 0.011437106518659963, 0.43206468243126334]], [[-2.9031134822855886, 0.5382822365339666, -0.016447573903391646, 0.005320263440006065, 0.4325131567302939, 0.06644344026178008, 0.03421146402692185, 0.008681118464491495, 0.002735746922730261, 0.0036419527032807214, 2.4686509729483446e-05, 0.17146214500827822, 0.11942456547026149, 0.007713553154167687, -0.10404983136035126], 7174, 0.20718899641719407, 0.19603220583989722, 0.6738221354892668, 0.7037914691943128, [-2.9031134822855886, 0.5382822365339666, -0.016447573903391646, 0.005320263440006065, 0.4325131567302939, 0.06644344026178008, 0.03421146402692185, 0.008681118464491495, 0.002735746922730261, 0.0036419527032807214, 2.4686509729483446e-05, 0.17146214500827822, 0.11942456547026149, 0.007713553154167687, -0.10404983136035126]], [[-3.0439647335206717, -0.6117724690321167, 0.18213500345385292, 0.009464057912028066, 0.32698786341471, 0.05795110068799406, 0.034137866625744875, 0.010023250308183813, 0.002563606954245883, 0.002593863096755299, 2.709567207961412e-05, 0.1367413449807055, 0.1461039916855741, 0.011450362270787082, -0.07651402221893108], 7174, 0.15717925766486696, 0.14478324757312988, 0.7732088095901868, 0.7939782548090326, [-3.0439647335206717, -0.6117724690321167, 0.18213500345385292, 0.009464057912028066, 0.32698786341471, 0.05795110068799406, 0.034137866625744875, 0.010023250308183813, 0.002563606954245883, 0.002593863096755299, 2.709567207961412e-05, 0.1367413449807055, 0.1461039916855741, 0.011450362270787082, -0.07651402221893108]], [[-2.602295846512887, 0.3947494428048323, 0.1085035884670944, 0.008022923653702788, 0.594892786105535, 0.2590206767116225, -0.05898751277735367, 0.011098356400263604, 0.005055068280421796, 0.0008758709359507434, 5.393142093390861e-05, 0.0794945247272689, 0.06408132539389362, 0.004780592799405478, 0.44418883607861454], 10925, 0.20939408234466933, 0.20034234517091426, 0.6712128146453089, 0.6905263157894737, [-2.602295846512887, 0.3947494428048323, 0.1085035884670944, 0.008022923653702788, 0.594892786105535, 0.2590206767116225, -0.05898751277735367, 0.011098356400263604, 0.005055068280421796, 0.0008758709359507434, 5.393142093390861e-05, 0.0794945247272689, 0.06408132539389362, 0.004780592799405478, 0.44418883607861454]], [[-2.829928822379401, -1.3797429027342236, 0.36132366572134805, 0.011046825346021898, 0.9201495429486878, 0.20540372826099682, -0.022105942379768855, 0.014282997185782393, 0.004472089407521135, 0.0008773786765507896, 1.5252209090650597e-05, 0.08330014164905011, 0.09372984965734313, 0.005938898730186415, 0.39391599892385204], 10925, 0.16138442942055903, 0.14885126079925112, 0.7676887871853547, 0.7891990846681922, [-2.829928822379401, -1.3797429027342236, 0.36132366572134805, 0.011046825346021898, 0.9201495429486878, 0.20540372826099682, -0.022105942379768855, 0.014282997185782393, 0.004472089407521135, 0.0008773786765507896, 1.5252209090650597e-05, 0.08330014164905011, 0.09372984965734313, 0.005938898730186415, 0.39391599892385204]], [[-3.7016802687488264, 0.5706879790061961, -0.023678956376819976, 0.022511223640924158, 0.9009478319832623, 0.37733484818252255, -0.028987645649907454, 0.14817812035060057, 0.03960060551166259, 0.03357812078364654, 0.0041265882851587955, 0.06576753024966404, 0.0024829278355898115, 0.003573967864944533, -0.09109072259495986], 10925, 0.19943950340503905, 0.19016163703569608, 0.6975743707093821, 0.7163386727688787, [-3.7016802687488264, 0.5706879790061961, -0.023678956376819976, 0.022511223640924158, 0.9009478319832623, 0.37733484818252255, -0.028987645649907454, 0.14817812035060057, 0.03960060551166259, 0.03357812078364654, 0.0041265882851587955, 0.06576753024966404, 0.0024829278355898115, 0.003573967864944533, -0.09109072259495986]]], 102: [[[0.13712811800183414, 0.4927012038518605, 0.021038444056699458, 0.05226269349258093, 0.02888003873228171, 0.0068637790693118214, 0.6258378965389537, 0.4408543039982612, 0.05735186185205881, -0.009296667711192698, 1.343850218099183, -0.7522824639563478, 0.14047558498528856, 0.0018478918609515125, 0.0031628069163111366, 0.003395457171358063, 0.0010683378194236922, 0.5508785256679257, -0.024304904874060815, -0.004178221901967635, -0.0008444650121427641, -0.2843666890861884, -0.12055024776419151, 0.05606845978095498, 0.0], 1366, 0.20588023966378688, 0.18342604023800996, 0.7174231332357247, 0.719619326500732, [0.13712811800183414, 0.4927012038518605, 0.021038444056699458, 0.05226269349258093, 0.02888003873228171, 0.0068637790693118214, 0.6258378965389537, 0.4408543039982612, 0.05735186185205881, -0.009296667711192698, 1.343850218099183, -0.7522824639563478, 0.14047558498528856, 0.0018478918609515125, 0.0031628069163111366, 0.003395457171358063, 0.0010683378194236922, 0.5508785256679257, -0.024304904874060815, -0.004178221901967635, -0.0008444650121427641, -0.2843666890861884, -0.12055024776419151, 0.05606845978095498, 0.0]], [[0.9275812948118847, 3.7942151593933837, 0.12095159076432495, 0.38022297556781526, 0.3452431595683004, 0.016037374952047607, 6.449437754593796, 2.0598333638145436, 0.47196117944222454, 0.017462877861973293, 13.83447510288128, -1.9708515042934374, 1.1810759213130684, 0.09736891162282983, 0.011894363724522102, 0.029004031147354822, -0.012209465223612433, 2.361253924753806, 0.3473544565493243, -0.026343849102833886, 0.014881831382770973, -1.897249765014185, -2.041092118851447, 0.2925356678350352, 0.0], 1366, 14.241417325897455, 12.894548281589493, 0.01903367496339678, 0.017569546120058566, [0.9275812948118847, 3.7942151593933837, 0.12095159076432495, 0.38022297556781526, 0.3452431595683004, 0.016037374952047607, 6.449437754593796, 2.0598333638145436, 0.47196117944222454, 0.017462877861973293, 13.83447510288128, -1.9708515042934374, 1.1810759213130684, 0.09736891162282983, 0.011894363724522102, 0.029004031147354822, -0.012209465223612433, 2.361253924753806, 0.3473544565493243, -0.026343849102833886, 0.014881831382770973, -1.897249765014185, -2.041092118851447, 0.2925356678350352, 0.0]], [[], 1366, 13.227910098576967, 13.07179025765654, 0.0, 0.0, [54.029384432837524, 0.1545739761822488, -0.1192719022448085, 0.33800902568471897, -0.006692666492829933, -0.023614129726395285, 1.5941210816047318, -0.038606973786183274, 0.05672141677361291, 0.10933794483789455, 1.686637116784492, -1.4079107517349154, 0.4788485023570763, -0.07994344771425166, -0.02753139506485411, 0.12731898533455122, 0.24789856610693956, 2.6681994239723297, -2.680777837789158, -0.03849172186684821, 0.4055850365423982, -1.8516278940447553, -0.14854371889669216, 0.21609204816377073, 0.0]], [[-3.508778365169688, 0.25540871886318334, -0.012754523828810477, -0.04018226500675454, 0.7685948959930218, 0.042228639905819286, 0.01395792589315287, 0.003255893201528539, 0.0014594454410194087, 0.0018083385117465005, 1.0761502670875025e-05, 0.03296200958020751, 0.16268675065636248, 0.015379895964805814, 0.0], 1708, 0.2252698161439763, 0.21448965496994538, 0.6235362997658079, 0.6516393442622951, [-3.508778365169688, 0.25540871886318334, -0.012754523828810477, -0.04018226500675454, 0.7685948959930218, 0.042228639905819286, 0.01395792589315287, 0.003255893201528539, 0.0014594454410194087, 0.0018083385117465005, 1.0761502670875025e-05, 0.03296200958020751, 0.16268675065636248, 0.015379895964805814, 0.0]], [[-4.1094369211793484, -0.003074370883226063, 0.018293215542529575, -0.03511931471387758, 0.5554361421151446, 0.03201114743085855, 0.019771240176108394, 0.0024142917106668633, 0.0026656528778725196, 0.0012356722270222352, 5.98346125247747e-06, 0.09243699356132853, 0.1085300851375297, 0.026019613630537536, 0.0], 1708, 0.19059486157604608, 0.17127479842494422, 0.7131147540983607, 0.7628805620608899, [-4.1094369211793484, -0.003074370883226063, 0.018293215542529575, -0.03511931471387758, 0.5554361421151446, 0.03201114743085855, 0.019771240176108394, 0.0024142917106668633, 0.0026656528778725196, 0.0012356722270222352, 5.98346125247747e-06, 0.09243699356132853, 0.1085300851375297, 0.026019613630537536, 0.0]], [[-1.885142525461784, -0.6376663461471509, 0.315631414794211, 0.019497228028733535, -0.1769634811716885, -0.02639153666939858, 0.014752190771915108, 0.6446455353727424, 0.4788103385040406, -0.055506226335215285, 0.08951045203271904, -0.07972484561861312, 0.047542727883239745, 0.0016767635425664871, 0.0], 1708, 0.08201389661200001, 0.0639720747010219, 0.9104215456674473, 0.9233021077283372, [-1.885142525461784, -0.6376663461471509, 0.315631414794211, 0.019497228028733535, -0.1769634811716885, -0.02639153666939858, 0.014752190771915108, 0.6446455353727424, 0.4788103385040406, -0.055506226335215285, 0.08951045203271904, -0.07972484561861312, 0.047542727883239745, 0.0016767635425664871, 0.0]], [[-2.2799880302365505, -0.11283987548082855, 0.15539126074924192, -0.014061344956928023, 0.41312464745701044, 0.07716097448567671, 0.03469902950904987, 0.0030338957286759863, 0.004855288461260001, 0.0031479531790048, -3.813964927084318e-05, 0.17598303584836353, 0.24011611065955793, 0.007898439790880427, 0.0], 4965, 0.20537192598517057, 0.19537567504197756, 0.676737160120846, 0.7069486404833837, [-2.2799880302365505, -0.11283987548082855, 0.15539126074924192, -0.014061344956928023, 0.41312464745701044, 0.07716097448567671, 0.03469902950904987, 0.0030338957286759863, 0.004855288461260001, 0.0031479531790048, -3.813964927084318e-05, 0.17598303584836353, 0.24011611065955793, 0.007898439790880427, 0.0]], [[-3.050166180977345, -0.9433848761814876, 0.11843652732304263, -0.02512658116198383, 0.17832609959773124, 0.06718759465309447, 0.054277344317525726, 0.010343754288439436, -0.00038452713445757714, 0.004961376000895506, 7.979676520625864e-06, 0.3151870481722046, 0.2861531427645455, 0.013369068399419752, 0.0], 4965, 0.15855533255683116, 0.1443088281009418, 0.7766364551863041, 0.8016112789526687, [-3.050166180977345, -0.9433848761814876, 0.11843652732304263, -0.02512658116198383, 0.17832609959773124, 0.06718759465309447, 0.054277344317525726, 0.010343754288439436, -0.00038452713445757714, 0.004961376000895506, 7.979676520625864e-06, 0.3151870481722046, 0.2861531427645455, 0.013369068399419752, 0.0]], [[-1.8678051590445715, -0.6368800020455602, 0.29103586269865567, 0.009064889534709127, 0.5258147390455657, 0.21620690495274825, -0.05191111619450412, 0.011714679922544121, 0.003855435576448466, 0.0011719570206865937, 5.0976007945707014e-05, 0.021454885186027152, 0.02427751808465933, 0.008544536066325865, 0.0], 7547, 0.20798242217680263, 0.19765134853225816, 0.6707300914270571, 0.7027958129057904, [-1.8678051590445715, -0.6368800020455602, 0.29103586269865567, 0.009064889534709127, 0.5258147390455657, 0.21620690495274825, -0.05191111619450412, 0.011714679922544121, 0.003855435576448466, 0.0011719570206865937, 5.0976007945707014e-05, 0.021454885186027152, 0.02427751808465933, 0.008544536066325865, 0.0]], [[-2.9497824405598276, -0.3127309543246271, 0.20072350691723453, 0.033987783891389525, 0.688925679903362, 0.2813939678679852, -0.09153190972716604, 0.011321318413325222, 0.0043325346810324985, 0.00033332668611775, 1.8357430506857696e-05, -0.13815617139294556, 0.09434192975735646, 0.0166959228700031, 0.0], 7547, 0.1573683188516847, 0.14373400002558323, 0.7699748244335498, 0.8011130250430635, [-2.9497824405598276, -0.3127309543246271, 0.20072350691723453, 0.033987783891389525, 0.688925679903362, 0.2813939678679852, -0.09153190972716604, 0.011321318413325222, 0.0043325346810324985, 0.00033332668611775, 1.8357430506857696e-05, -0.13815617139294556, 0.09434192975735646, 0.0166959228700031, 0.0]], [[-3.243963830003853, 0.23418164953184148, 0.003380360478027167, 0.03307627025707523, 0.7337546534767467, 0.29647953952423445, -0.00721848858087909, 0.26328525130562436, -0.03775071885265907, 0.033296167067715425, 0.005348973559800837, -0.0928794226277133, -0.026009086349338555, 0.006810685092664589, 0.0], 7547, 0.19632388804670894, 0.18651962741496686, 0.7045183516629124, 0.7326089837021333, [-3.243963830003853, 0.23418164953184148, 0.003380360478027167, 0.03307627025707523, 0.7337546534767467, 0.29647953952423445, -0.00721848858087909, 0.26328525130562436, -0.03775071885265907, 0.033296167067715425, 0.005348973559800837, -0.0928794226277133, -0.026009086349338555, 0.006810685092664589, 0.0]]]}
cross91={('2021', 'San José State', 'Southern Utah'): 1, ('2021', 'Jacksonville State', 'UAB'): -1, ('2021', 'Ball State', 'Western Illinois'): 1, ('2021', 'Buffalo', 'Wagner'): 1, ('2021', 'Coastal Carolina', 'The Citadel'): 1, ('2021', 'Tulsa', 'UC Davis'): 1, ('2021', 'Utah', 'Weber State'): 1, ('2021', 'New Mexico', 'Houston Christian'): 1, ('2021', 'Western Kentucky', 'UT Martin'): 1, ('2021', 'Florida International', 'Long Island University'): 1, ('2021', 'UNLV', 'Eastern Washington'): 1, ('2021', 'Arizona State', 'Southern Utah'): 1, ('2021', 'Eastern Michigan', 'Saint Francis'): 1, ('2021', 'Kansas', 'South Dakota'): 1, ('2021', 'Colorado State', 'South Dakota State'): 1, ('2021', 'Colorado', 'Northern Colorado'): 1, ('2021', 'Nebraska', 'Fordham'): 1, ('2021', 'UConn', 'Holy Cross'): 1, ('2021', 'Boston College', 'Colgate'): 1, ('2021', 'Air Force', 'Lafayette'): 1, ('2021', 'Wyoming', 'Montana State'): 1, ('2021', 'Iowa State', 'Northern Iowa'): 1, ('2021', 'Georgia Southern', 'Gardner-Webb'): 1, ('2021', 'Liberty', 'Campbell'): 1, ('2021', 'Arkansas State', 'Central Arkansas'): 1, ('2021', 'Memphis', 'Nicholls'): 1, ('2021', 'Oklahoma State', 'Missouri State'): 1, ('2021', 'South Carolina', 'Eastern Illinois'): 1, ('2021', 'Troy', 'Southern'): 1, ('2021', 'Middle Tennessee', 'Monmouth'): 1, ('2021', 'SMU', 'Abilene Christian'): 1, ('2021', 'Toledo', 'Norfolk State'): 1, ('2021', 'Virginia', 'William & Mary'): 1, ('2021', 'North Texas', 'Northwestern State'): 1, ('2021', 'TCU', 'Duquesne'): 1, ('2021', 'Vanderbilt', 'East Tennessee State'): 1, ('2021', 'Washington', 'Montana'): 1, ('2021', 'UTEP', 'Bethune-Cookman'): 1, ('2021', "Hawai'i", 'Portland State'): 1, ('2021', 'Duke', 'North Carolina A&T'): 1, ('2021', 'Utah State', 'North Dakota'): 1, ('2021', 'Kent State', 'VMI'): 1, ('2021', 'Auburn', 'Alabama State'): 1, ('2021', 'Michigan State', 'Youngstown State'): 1, ('2021', 'Wake Forest', 'Norfolk State'): 1, ('2021', 'Georgia Tech', 'Kennesaw State'): 1, ('2021', 'Northwestern', 'Indiana State'): 1, ('2021', 'Tulane', 'Morgan State'): 1, ('2021', 'Ohio', 'Duquesne'): 1, ('2021', 'Central Michigan', 'Robert Morris'): 1, ('2021', 'Cincinnati', 'Murray State'): 1, ('2021', 'Alabama', 'Mercer'): 1, ('2021', 'West Virginia', 'Long Island University'): 1, ('2021', 'Clemson', 'South Carolina State'): 1, ('2021', 'Western Michigan', 'Illinois State'): 1, ('2021', 'UTSA', 'Lamar'): 1, ('2021', 'Charlotte', 'Gardner-Webb'): 1, ('2021', 'Washington State', 'Portland State'): 1, ('2021', 'UCF', 'Bethune-Cookman'): 1, ('2021', 'Marshall', 'North Carolina Central'): 1, ('2021', 'Baylor', 'Texas Southern'): 1, ('2021', 'Louisville', 'Eastern Kentucky'): 1, ('2021', 'Oklahoma', 'Western Carolina'): 1, ('2021', 'Old Dominion', 'Hampton'): 1, ('2021', 'Louisiana', 'Nicholls'): 1, ('2021', 'Kansas State', 'Southern Illinois'): 1, ('2021', 'Louisiana Tech', 'SE Louisiana'): 1, ('2021', 'Southern Miss', 'Grambling'): 1, ('2021', 'Texas Tech', 'Stephen F. Austin'): 1, ('2021', 'Ole Miss', 'Austin Peay'): 1, ('2021', 'Maryland', 'Howard'): 1, ('2021', 'Indiana', 'Idaho'): 1, ('2021', 'LSU', 'McNeese'): 1, ('2021', 'Florida State', 'Jacksonville State'): 1, ('2021', 'Fresno State', 'Cal Poly'): 1, ('2021', 'Nevada', 'Idaho State'): 1, ('2021', 'Syracuse', 'UAlbany'): 1, ('2021', 'Missouri', 'Southeast Missouri State'): 1, ('2021', 'Tennessee', 'Tennessee Tech'): 1, ('2021', 'Kentucky', 'Chattanooga'): 1, ('2021', 'Miami (OH)', 'Long Island University'): 1, ('2021', 'Rutgers', 'Delaware'): 1, ('2021', 'Oregon State', 'Idaho'): 1, ('2021', 'App State', 'Elon'): 1, ('2021', 'Akron', 'Bryant'): 1, ('2021', 'California', 'Sacramento State'): 1, ('2021', 'Bowling Green', 'Murray State'): 1, ('2021', 'Florida Atlantic', 'Fordham'): 1, ('2021', 'South Florida', 'Florida A&M'): 1, ('2021', 'Texas State', 'Incarnate Word'): 1, ('2021', 'Houston', 'Grambling'): 1, ('2021', 'Oregon', 'Stony Brook'): 1, ('2021', 'NC State', 'Furman'): 1, ('2021', 'UL Monroe', 'Jackson State'): 1, ('2021', 'South Alabama', 'Alcorn State'): 1, ('2021', 'New Mexico State', 'South Carolina State'): 1, ('2021', 'Arizona', 'Northern Arizona'): 1, ('2021', 'Pittsburgh', 'New Hampshire'): 1, ('2021', 'Penn State', 'Villanova'): 1, ('2021', 'Temple', 'Wagner'): 1, ('2021', 'Virginia Tech', 'Richmond'): 1, ('2021', 'Miami', 'Central Connecticut'): 1, ('2021', 'Northern Illinois', 'Maine'): 1, ('2021', 'San Diego State', 'Towson'): 1, ('2021', 'East Carolina', 'Charleston Southern'): 1, ('2021', 'Rice', 'Texas Southern'): 1, ('2021', 'UConn', 'Yale'): 1, ('2021', 'Arkansas', 'Arkansas-Pine Bluff'): 1, ('2021', 'BYU', 'Idaho State'): 1, ('2021', 'Massachusetts', 'Rhode Island'): 1, ('2021', 'Army', 'Bucknell'): 1, ('2021', 'Florida', 'Samford'): 1, ('2021', 'Massachusetts', 'Maine'): 1, ('2021', 'North Carolina', 'Wofford'): 1, ('2021', 'Texas A&M', 'Prairie View A&M'): 1, ('2021', 'Georgia', 'Charleston Southern'): 1, ('2021', 'Mississippi State', 'Tennessee State'): 1, ('2022', 'Western Kentucky', 'Austin Peay'): 1, ('2022', 'UNLV', 'Idaho State'): 1, ('2022', 'Florida State', 'Duquesne'): 1, ('2022', 'North Carolina', 'Florida A&M'): 1, ('2022', 'Akron', 'Saint Francis'): 1, ('2022', 'Florida International', 'Bryant'): 1, ('2022', 'UCF', 'South Carolina State'): 1, ('2022', 'Toledo', 'Long Island University'): 1, ('2022', 'Wake Forest', 'VMI'): 1, ('2022', 'Northern Illinois', 'Eastern Illinois'): 1, ('2022', 'UAB', 'Alabama A&M'): 1, ('2022', 'Arizona State', 'Northern Arizona'): 1, ('2022', 'Fresno State', 'Cal Poly'): 1, ('2022', 'San José State', 'Portland State'): 1, ('2022', 'Charlotte', 'William & Mary'): 1, ('2022', 'Eastern Michigan', 'Eastern Kentucky'): 1, ('2022', 'Kansas', 'Tennessee Tech'): 1, ('2022', 'UConn', 'Central Connecticut'): 1, ('2022', 'Navy', 'Delaware'): 1, ('2022', 'Texas A&M', 'Sam Houston'): 1, ('2022', 'Iowa', 'South Dakota State'): 1, ('2022', 'Virginia', 'Richmond'): 1, ('2022', 'Air Force', 'Northern Iowa'): 1, ('2022', 'Iowa State', 'Southeast Missouri State'): 1, ('2022', 'Miami', 'Bethune-Cookman'): 1, ('2022', 'Marshall', 'Norfolk State'): 1, ('2022', 'Nebraska', 'North Dakota'): 1, ('2022', 'California', 'UC Davis'): 1, ('2022', 'South Alabama', 'Nicholls'): 1, ('2022', 'Georgia Southern', 'Morgan State'): 1, ('2022', 'Auburn', 'Mercer'): 1, ('2022', 'Arkansas State', 'Grambling'): 1, ('2022', 'Baylor', 'UAlbany'): 1, ('2022', 'Wisconsin', 'Illinois State'): 1, ('2022', 'Louisiana', 'SE Louisiana'): 1, ('2022', 'Vanderbilt', 'Elon'): 1, ('2022', 'Kansas State', 'South Dakota'): 1, ('2022', 'Texas Tech', 'Murray State'): 1, ('2022', 'Stanford', 'Colgate'): 1, ('2022', 'New Mexico', 'Maine'): 1, ('2022', 'Washington State', 'Idaho'): 1, ('2022', 'Minnesota', 'Western Illinois'): 1, ('2022', 'NC State', 'Charleston Southern'): 1, ('2022', 'Utah', 'Southern Utah'): 1, ('2022', 'Temple', 'Lafayette'): 1, ('2022', 'Cincinnati', 'Kennesaw State'): 1, ('2022', 'Clemson', 'Furman'): 1, ('2022', 'Purdue', 'Indiana State'): 1, ('2022', 'Georgia', 'Samford'): 1, ('2022', 'Washington', 'Portland State'): 1, ('2022', 'James Madison', 'Norfolk State'): 1, ('2022', 'Rutgers', 'Wagner'): 1, ('2022', 'Wyoming', 'Northern Colorado'): 1, ('2022', 'Bowling Green', 'Eastern Kentucky'): 1, ('2022', 'UCLA', 'Alabama State'): 1, ('2022', 'Nevada', 'Incarnate Word'): 1, ('2022', 'Coastal Carolina', 'Gardner-Webb'): 1, ('2022', 'Florida Atlantic', 'SE Louisiana'): 1, ('2022', 'Miami (OH)', 'Robert Morris'): 1, ('2022', 'Buffalo', 'Holy Cross'): 1, ('2022', 'Louisiana Tech', 'Stephen F. Austin'): 1, ('2022', 'Georgia Tech', 'Western Carolina'): 1, ('2022', 'Ole Miss', 'Central Arkansas'): 1, ('2022', 'Tulane', 'Alcorn State'): 1, ('2022', 'SMU', 'Lamar'): 1, ('2022', 'Utah State', 'Weber State'): 1, ('2022', 'South Florida', 'Howard'): 1, ('2022', 'Troy', 'Alabama A&M'): 1, ('2022', 'LSU', 'Southern'): 1, ('2022', 'Rice', 'McNeese'): 1, ('2022', 'North Texas', 'Texas Southern'): 1, ('2022', 'TCU', 'Tarleton State'): 1, ('2022', 'Indiana', 'Idaho'): 1, ('2022', 'UL Monroe', 'Nicholls'): 1, ('2022', 'San Diego State', 'Idaho State'): 1, ('2022', 'Oregon', 'Eastern Washington'): 1, ('2022', 'Virginia Tech', 'Wofford'): 1, ('2022', 'Army', 'Villanova'): 1, ('2022', 'Missouri', 'Abilene Christian'): 1, ('2022', 'Kent State', 'Long Island University'): 1, ('2022', 'Kentucky', 'Youngstown State'): 1, ('2022', 'Northwestern', 'Southern Illinois'): 1, ('2022', 'West Virginia', 'Towson'): 1, ('2022', 'Central Michigan', 'Bucknell'): 1, ('2022', 'Ball State', 'Murray State'): 1, ('2022', 'Massachusetts', 'Stony Brook'): 1, ('2022', 'Boise State', 'UT Martin'): 1, ('2022', 'East Carolina', 'Campbell'): 1, ('2022', 'Duke', 'North Carolina A&T'): 1, ('2022', 'Oklahoma State', 'Arkansas-Pine Bluff'): 1, ('2022', 'Middle Tennessee', 'Tennessee State'): 1, ('2022', 'Southern Miss', 'Northwestern State'): 1, ('2022', 'Arkansas', 'Missouri State'): 1, ('2022', 'Tulsa', 'Jacksonville State'): 1, ('2022', 'Boston College', 'Maine'): 1, ('2022', 'Oregon State', 'Montana State'): 1, ('2022', 'Arizona', 'North Dakota State'): 1, ('2022', "Hawai'i", 'Duquesne'): 1, ('2022', 'Illinois', 'Chattanooga'): 1, ('2022', 'Pittsburgh', 'Rhode Island'): 1, ('2022', 'Ohio', 'Fordham'): 1, ('2022', 'UTSA', 'Texas Southern'): 1, ('2022', 'Colorado State', 'Sacramento State'): 1, ('2022', 'Texas State', 'Houston Christian'): 1, ('2022', 'South Carolina', 'South Carolina State'): 1, ('2022', 'App State', 'The Citadel'): 1, ('2022', 'Marshall', 'Gardner-Webb'): 1, ('2022', 'Syracuse', 'Wagner'): 1, ('2022', 'Western Michigan', 'New Hampshire'): 1, ('2022', 'Florida', 'Eastern Washington'): 1, ('2022', 'Army', 'Colgate'): 1, ('2022', 'Liberty', 'Gardner-Webb'): 1, ('2022', 'Tennessee', 'UT Martin'): 1, ('2022', 'App State', 'Robert Morris'): 1, ('2022', 'New Mexico State', 'Lamar'): 1, ('2022', 'Alabama', 'Austin Peay'): 1, ('2022', 'Mississippi State', 'East Tennessee State'): 1, ('2022', 'Memphis', 'North Alabama'): 1, ('2022', 'BYU', 'Utah Tech'): 1, ('2022', 'New Mexico State', 'Valparaiso'): 1, ('2023', 'Western Michigan', 'Saint Francis'): 1, ('2023', 'Wake Forest', 'Elon'): 1, ('2023', 'Georgia State', 'Rhode Island'): 1, ('2023', 'Tulsa', 'Arkansas-Pine Bluff'): 1, ('2023', 'Missouri', 'South Dakota'): 1, ('2023', 'UAB', 'North Carolina A&T'): 1, ('2023', 'Arizona State', 'Southern Utah'): 1, ('2023', 'Eastern Michigan', 'Howard'): 1, ('2023', 'Kansas', 'Missouri State'): 1, ('2023', 'Air Force', 'Robert Morris'): 1, ('2023', 'Iowa State', 'Northern Iowa'): 1, ('2023', 'Ohio', 'Long Island University'): 1, ('2023', 'Jacksonville State', 'East Tennessee State'): 1, ('2023', 'Ole Miss', 'Mercer'): 1, ('2023', 'Oregon', 'Portland State'): 1, ('2023', 'Notre Dame', 'Tennessee State'): 1, ('2023', 'Maryland', 'Towson'): 1, ('2023', 'Cincinnati', 'Eastern Kentucky'): 1, ('2023', 'App State', 'Gardner-Webb'): 1, ('2023', 'Pittsburgh', 'Wofford'): 1, ('2023', 'Syracuse', 'Colgate'): 1, ('2023', 'Mississippi State', 'SE Louisiana'): 1, ('2023', 'UNLV', 'Bryant'): 1, ('2023', 'Arkansas', 'Western Carolina'): 1, ('2023', 'Florida Atlantic', 'Monmouth'): 1, ('2023', 'Marshall', 'UAlbany'): 1, ('2023', 'Georgia', 'UT Martin'): 1, ('2023', 'James Madison', 'Bucknell'): 1, ('2023', 'Charlotte', 'South Carolina State'): 1, ('2023', 'Georgia Southern', 'The Citadel'): 1, ('2023', 'Florida International', 'Maine'): 1, ('2023', 'Vanderbilt', 'Alabama A&M'): 1, ('2023', 'Southern Miss', 'Alcorn State'): 1, ('2023', 'Oklahoma State', 'Central Arkansas'): 1, ('2023', 'Troy', 'Stephen F. Austin'): 1, ('2023', 'Memphis', 'Bethune-Cookman'): 1, ('2023', 'Kansas State', 'Southeast Missouri State'): 1, ('2023', 'Louisiana', 'Northwestern State'): 1, ('2023', 'UTEP', 'Incarnate Word'): 1, ('2023', 'New Mexico State', 'Western Illinois'): 1, ('2023', 'Arizona', 'Northern Arizona'): 1, ('2023', 'San Diego State', 'Idaho State'): 1, ('2023', 'Louisville', 'Murray State'): 1, ('2023', 'Indiana', 'Indiana State'): 1, ('2023', 'Army', 'Delaware State'): 1, ('2023', 'Boston College', 'Holy Cross'): 1, ('2023', 'Ohio State', 'Youngstown State'): 1, ('2023', 'Penn State', 'Delaware'): 1, ('2023', 'Georgia Tech', 'South Carolina State'): 1, ('2023', 'Central Michigan', 'New Hampshire'): 1, ('2023', 'Bowling Green', 'Eastern Illinois'): 1, ('2023', 'Clemson', 'Charleston Southern'): 1, ('2023', 'BYU', 'Southern Utah'): 1, ('2023', 'Kentucky', 'Eastern Kentucky'): 1, ('2023', 'Navy', 'Wagner'): 1, ('2023', 'Northern Illinois', 'Southern Illinois'): 1, ('2023', 'Michigan State', 'Richmond'): 1, ('2023', 'Toledo', 'Texas Southern'): 1, ('2023', 'Wyoming', 'Portland State'): 1, ('2023', 'San José State', 'Cal Poly'): 1, ('2023', 'Tennessee', 'Austin Peay'): 1, ('2023', 'South Alabama', 'SE Louisiana'): 1, ('2023', 'Duke', 'Lafayette'): 1, ('2023', 'Buffalo', 'Fordham'): 1, ('2023', 'West Virginia', 'Duquesne'): 1, ('2023', 'Akron', 'Morgan State'): 1, ('2023', 'South Florida', 'Florida A&M'): 1, ('2023', 'Nevada', 'Idaho'): 1, ('2023', 'Western Kentucky', 'Houston Christian'): 1, ('2023', 'Louisiana Tech', 'Northwestern State'): 1, ('2023', 'Florida', 'McNeese'): 1, ('2023', 'LSU', 'Grambling'): 1, ('2023', 'South Carolina', 'Furman'): 1, ('2023', 'New Mexico', 'Tennessee Tech'): 1, ('2023', 'UL Monroe', 'Lamar'): 1, ('2023', 'Utah State', 'Idaho State'): 1, ('2023', 'TCU', 'Nicholls'): 1, ('2023', 'Oregon State', 'UC Davis'): 1, ('2023', 'Fresno State', 'Eastern Washington'): 1, ('2023', "Hawai'i", 'UAlbany'): 1, ('2023', 'Miami', 'Bethune-Cookman'): 1, ('2023', 'Baylor', 'Long Island University'): 1, ('2023', 'Boise State', 'North Dakota'): 1, ('2023', 'Kent State', 'Central Connecticut'): 1, ('2023', 'Utah', 'Weber State'): 1, ('2023', 'NC State', 'VMI'): 1, ('2023', 'Temple', 'Norfolk State'): 1, ('2023', 'Ball State', 'Indiana State'): 1, ('2023', 'California', 'Idaho'): 1, ('2023', 'Washington State', 'Northern Colorado'): 1, ('2023', 'UCLA', 'North Carolina Central'): 1, ('2023', 'UCF', 'Villanova'): 1, ('2023', 'Rice', 'Texas Southern'): 1, ('2023', 'Coastal Carolina', 'Duquesne'): 1, ('2023', 'SMU', 'Prairie View A&M'): 1, ('2023', 'Texas Tech', 'Tarleton State'): 1, ('2023', 'Arkansas State', 'Stony Brook'): 1, ('2023', 'Middle Tennessee', 'Murray State'): 1, ('2023', 'Auburn', 'Samford'): 1, ('2023', 'Stanford', 'Sacramento State'): 1, ('2023', 'Texas State', 'Jackson State'): 1, ('2023', 'Old Dominion', 'East Texas A&M'): 1, ('2023', 'Miami (OH)', 'Delaware State'): 1, ('2023', 'East Carolina', 'Gardner-Webb'): 1, ('2023', 'Tulane', 'Nicholls'): 1, ('2023', 'Rutgers', 'Wagner'): 1, ('2023', 'Colorado State', 'Utah Tech'): 1, ('2023', 'North Texas', 'Abilene Christian'): 1, ('2023', 'Virginia', 'William & Mary'): 1, ('2023', 'Northwestern', 'Howard'): 1, ('2023', 'North Carolina', 'Campbell'): 1, ('2023', 'Sam Houston', 'Kennesaw State'): 1, ('2023', 'Massachusetts', 'Merrimack'): 1, ('2023', 'Army', 'Holy Cross'): 1, ('2023', 'Alabama', 'Chattanooga'): 1, ('2023', 'Texas A&M', 'Abilene Christian'): 1, ('2023', 'UConn', 'Sacred Heart'): 1, ('2023', 'Florida State', 'North Alabama'): 1, ('2024', 'New Mexico', 'Montana State'): 1, ('2024', "Hawai'i", 'Delaware State'): 1, ('2024', 'Rutgers', 'Howard'): 1, ('2024', 'UL Monroe', 'Jackson State'): 1, ('2024', 'NC State', 'Western Carolina'): 1, ('2024', 'UCF', 'New Hampshire'): 1, ('2024', 'Wake Forest', 'North Carolina A&T'): 1, ('2024', 'Buffalo', 'Lafayette'): 1, ('2024', 'Bowling Green', 'Fordham'): 1, ('2024', 'Central Michigan', 'Central Connecticut'): 1, ('2024', 'Toledo', 'Duquesne'): 1, ('2024', 'Arkansas', 'Arkansas-Pine Bluff'): 1, ('2024', 'Colorado', 'North Dakota State'): 1, ('2024', 'Missouri', 'Murray State'): 1, ('2024', 'Kansas', 'Lindenwood'): 1, ('2024', 'Tulsa', 'Northwestern State'): 1, ('2024', 'Tulane', 'SE Louisiana'): 1, ('2024', 'UAB', 'Alcorn State'): 1, ('2024', 'Illinois', 'Eastern Illinois'): 1, ('2024', 'Utah', 'Southern Utah'): 1, ('2024', 'San José State', 'Sacramento State'): 1, ('2024', 'Army', 'Lehigh'): 1, ('2024', 'Duke', 'Elon'): 1, ('2024', 'Utah State', 'Robert Morris'): 1, ('2024', 'Navy', 'Bucknell'): 1, ('2024', 'Louisville', 'Austin Peay'): 1, ('2024', 'Purdue', 'Indiana State'): 1, ('2024', 'Iowa', 'Illinois State'): 1, ('2024', 'Tennessee', 'Chattanooga'): 1, ('2024', 'Oklahoma State', 'South Dakota State'): 1, ('2024', 'Cincinnati', 'Towson'): 1, ('2024', 'Washington State', 'Portland State'): 1, ('2024', 'App State', 'East Tennessee State'): 1, ('2024', 'Iowa State', 'North Dakota'): 1, ('2024', 'Air Force', 'Merrimack'): 1, ('2024', 'Northern Illinois', 'Western Illinois'): 1, ('2024', 'California', 'UC Davis'): 1, ('2024', 'Marshall', 'Stony Brook'): 1, ('2024', 'Virginia', 'Richmond'): 1, ('2024', 'Mississippi State', 'Eastern Kentucky'): 1, ('2024', 'Liberty', 'Campbell'): 1, ('2024', 'East Carolina', 'Norfolk State'): 1, ('2024', 'Oregon State', 'Idaho State'): 1, ('2024', 'Memphis', 'North Alabama'): 1, ('2024', 'Kansas State', 'UT Martin'): 1, ('2024', 'Baylor', 'Tarleton State'): 1, ('2024', 'South Florida', 'Bethune-Cookman'): 1, ('2024', 'Arkansas State', 'Central Arkansas'): 1, ('2024', 'Middle Tennessee', 'Tennessee Tech'): 1, ('2024', 'Ole Miss', 'Furman'): 1, ('2024', 'Oregon', 'Idaho'): 1, ('2024', 'Auburn', 'Alabama A&M'): 1, ('2024', 'Texas Tech', 'Abilene Christian'): 1, ('2024', 'Louisiana', 'Grambling'): 1, ('2024', 'San Diego State', 'East Texas A&M'): 1, ('2024', 'Texas State', 'Lamar'): 1, ('2024', 'BYU', 'Southern Illinois'): 1, ('2024', 'SMU', 'Houston Christian'): 1, ('2024', 'Louisiana Tech', 'Nicholls'): 1, ('2024', 'New Mexico State', 'Southeast Missouri State'): 1, ('2024', 'Washington', 'Weber State'): 1, ('2024', 'Indiana', 'Western Illinois'): 1, ('2024', 'Minnesota', 'Rhode Island'): 1, ('2024', 'UConn', 'Merrimack'): 1, ('2024', 'Texas A&M', 'McNeese'): 1, ('2024', 'Georgia', 'Tennessee Tech'): 1, ('2024', 'Ball State', 'Missouri State'): 1, ('2024', 'Kent State', 'Saint Francis'): 1, ('2024', 'UNLV', 'Utah Tech'): 1, ('2024', 'Wisconsin', 'South Dakota'): 1, ('2024', 'Boston College', 'Duquesne'): 1, ('2024', 'Wyoming', 'Idaho'): 1, ('2024', 'James Madison', 'Gardner-Webb'): 1, ('2024', 'Miami', 'Florida A&M'): 1, ('2024', 'West Virginia', 'UAlbany'): 1, ('2024', 'Stanford', 'Cal Poly'): 1, ('2024', 'Western Kentucky', 'Eastern Kentucky'): 1, ('2024', 'Georgia State', 'Chattanooga'): 1, ('2024', 'Coastal Carolina', 'William & Mary'): 1, ('2024', 'Rice', 'Texas Southern'): 1, ('2024', 'Florida', 'Samford'): 1, ('2024', 'Colorado State', 'Northern Colorado'): 1, ('2024', 'Southern Miss', 'SE Louisiana'): 1, ('2024', 'LSU', 'Nicholls'): 1, ('2024', 'North Texas', 'Stephen F. Austin'): 1, ('2024', 'Vanderbilt', 'Alcorn State'): 1, ('2024', 'TCU', 'Long Island University'): 1, ('2024', 'UTEP', 'Southern Utah'): 1, ('2024', 'Fresno State', 'Sacramento State'): 1, ('2024', 'Arizona', 'Northern Arizona'): 1, ('2024', 'South Alabama', 'Northwestern State'): 1, ('2024', 'Georgia Tech', 'VMI'): 1, ('2024', 'Michigan State', 'Prairie View A&M'): 1, ('2024', 'Ohio', 'Morgan State'): 1, ('2024', 'North Carolina', 'North Carolina Central'): 1, ('2024', 'Georgia Southern', 'South Carolina State'): 1, ('2024', 'Charlotte', 'Gardner-Webb'): 1, ('2024', 'Akron', 'Colgate'): 1, ('2024', 'Western Michigan', 'Bethune-Cookman'): 1, ('2024', 'Nebraska', 'Northern Iowa'): 1, ('2024', 'Northwestern', 'Eastern Illinois'): 1, ('2024', 'Maryland', 'Villanova'): 1, ('2024', 'Eastern Michigan', 'Saint Francis'): 1, ('2024', 'Nevada', 'Eastern Washington'): 1, ('2024', 'Pittsburgh', 'Youngstown State'): 1, ('2024', 'Massachusetts', 'Central Connecticut'): 1, ('2024', 'UTSA', 'Houston Christian'): 1, ('2024', 'Florida International', 'Monmouth'): 1, ('2024', 'Troy', 'Florida A&M'): 1, ('2024', 'Boise State', 'Portland State'): 1, ('2024', "Hawai'i", 'Northern Iowa'): 1, ('2024', 'Syracuse', 'Holy Cross'): 1, ('2024', 'Kennesaw State', 'UT Martin'): 1, ('2024', 'Florida Atlantic', 'Wagner'): 1, ('2024', 'Massachusetts', 'Wagner'): 1, ('2024', 'Oklahoma', 'Maine'): 1, ('2024', 'Kentucky', 'Murray State'): 1, ('2024', 'Alabama', 'Mercer'): 1, ('2024', 'Florida State', 'Charleston Southern'): 1, ('2024', 'Clemson', 'The Citadel'): 1, ('2024', 'South Carolina', 'Wofford'): 1, ('2025', 'UNLV', 'Idaho State'): 1, ('2025', 'Bowling Green', 'Lafayette'): 1, ('2025', 'UL Monroe', 'Saint Francis'): 1, ('2025', 'Delaware', 'Delaware State'): 1, ('2025', 'Oklahoma State', 'UT Martin'): 1, ('2025', 'Duke', 'Elon'): 1, ('2025', 'Missouri', 'Central Arkansas'): 1, ('2025', 'Houston', 'Stephen F. Austin'): 1, ('2025', 'UAB', 'Alabama State'): 1, ('2025', 'San Diego State', 'Stony Brook'): 1, ('2025', 'Army', 'Tarleton State'): 1, ('2025', 'Florida International', 'Bethune-Cookman'): 1, ('2025', 'Kansas', 'Wagner'): 1, ('2025', 'Illinois', 'Western Illinois'): 1, ('2025', 'Pittsburgh', 'Duquesne'): 1, ('2025', 'Navy', 'VMI'): 1, ('2025', 'Kent State', 'Merrimack'): 1, ('2025', 'Boston College', 'Fordham'): 1, ('2025', 'West Virginia', 'Robert Morris'): 1, ('2025', 'UConn', 'Central Connecticut'): 1, ('2025', 'Louisville', 'Eastern Kentucky'): 1, ('2025', 'Iowa State', 'South Dakota'): 1, ('2025', 'Northern Illinois', 'Holy Cross'): 1, ('2025', 'Air Force', 'Bucknell'): 1, ('2025', 'Liberty', 'Maine'): 1, ('2025', 'Oregon', 'Montana State'): 1, ('2025', 'Arkansas', 'Alabama A&M'): 1, ('2025', 'Memphis', 'Chattanooga'): 1, ('2025', 'Iowa', 'UAlbany'): 1, ('2025', 'James Madison', 'Weber State'): 1, ('2025', 'Oklahoma', 'Illinois State'): 1, ('2025', 'Florida', 'Long Island University'): 1, ('2025', 'Arkansas State', 'Southeast Missouri State'): 1, ('2025', 'Vanderbilt', 'Charleston Southern'): 1, ('2025', 'Troy', 'Nicholls'): 1, ('2025', 'Middle Tennessee', 'Austin Peay'): 1, ('2025', 'Western Kentucky', 'North Alabama'): 1, ('2025', 'Kansas State', 'North Dakota'): 1, ('2025', 'South Alabama', 'Morgan State'): 1, ('2025', 'Louisiana Tech', 'SE Louisiana'): 1, ('2025', 'Texas Tech', 'Arkansas-Pine Bluff'): 1, ('2025', 'Tulsa', 'Abilene Christian'): 1, ('2025', 'North Texas', 'Lamar'): 1, ('2025', 'BYU', 'Portland State'): 1, ('2025', 'New Mexico State', 'Bryant'): 1, ('2025', 'SMU', 'East Texas A&M'): 1, ('2025', 'Washington State', 'Idaho'): 1, ('2025', 'Arizona State', 'Northern Arizona'): 1, ('2025', 'Northwestern', 'Western Illinois'): 1, ('2025', 'Boise State', 'Eastern Washington'): 1, ('2025', 'Minnesota', 'Northwestern State'): 1, ('2025', 'Florida State', 'East Texas A&M'): 1, ('2025', 'Temple', 'Howard'): 1, ('2025', 'Wake Forest', 'Western Carolina'): 1, ('2025', 'New Mexico', 'Idaho State'): 1, ('2025', 'Buffalo', 'Saint Francis'): 1, ('2025', 'Georgia Tech', 'Gardner-Webb'): 1, ('2025', 'Tennessee', 'East Tennessee State'): 1, ('2025', 'App State', 'Lindenwood'): 1, ('2025', 'Georgia', 'Austin Peay'): 1, ('2025', 'Ohio State', 'Grambling'): 1, ('2025', 'Massachusetts', 'Bryant'): 1, ('2025', 'Wyoming', 'Northern Iowa'): 1, ('2025', 'Nevada', 'Sacramento State'): 1, ('2025', 'Southern Miss', 'Jackson State'): 1, ('2025', 'East Carolina', 'Campbell'): 1, ('2025', 'Utah', 'Cal Poly'): 1, ('2025', 'Old Dominion', 'North Carolina Central'): 1, ('2025', 'Florida Atlantic', 'Florida A&M'): 1, ('2025', 'California', 'Texas Southern'): 1, ('2025', 'Miami', 'Bethune-Cookman'): 1, ('2025', 'South Carolina', 'South Carolina State'): 1, ('2025', 'Eastern Michigan', 'Long Island University'): 1, ('2025', 'Colorado State', 'Northern Colorado'): 1, ('2025', 'UCF', 'North Carolina A&T'): 1, ('2025', 'Purdue', 'Southern Illinois'): 1, ('2025', 'Coastal Carolina', 'Charleston Southern'): 1, ('2025', 'Louisiana', 'McNeese'): 1, ('2025', 'UTEP', 'UT Martin'): 1, ('2025', 'Arizona', 'Weber State'): 1, ('2025', 'Washington', 'UC Davis'): 1, ('2025', 'Indiana', 'Indiana State'): 1, ('2025', 'Syracuse', 'Colgate'): 1, ('2025', 'Maryland', 'Towson'): 1, ('2025', 'Nebraska', 'Houston Christian'): 1, ('2025', 'Baylor', 'Samford'): 1, ('2025', 'Virginia', 'William & Mary'): 1, ('2025', 'Ball State', 'New Hampshire'): 1, ('2025', 'UTSA', 'Incarnate Word'): 1, ('2025', 'North Carolina', 'Richmond'): 1, ('2025', 'Cincinnati', 'Northwestern State'): 1, ('2025', 'Rutgers', 'Norfolk State'): 1, ('2025', 'Toledo', 'Morgan State'): 1, ('2025', 'Michigan State', 'Youngstown State'): 1, ('2025', 'Penn State', 'Villanova'): 1, ('2025', 'Mississippi State', 'Alcorn State'): 1, ('2025', 'Kennesaw State', 'Merrimack'): 1, ('2025', 'Charlotte', 'Monmouth'): 1, ('2025', 'Marshall', 'Eastern Kentucky'): 1, ('2025', 'Georgia State', 'Murray State'): 1, ('2025', 'Rice', 'Prairie View A&M'): 1, ('2025', 'TCU', 'Abilene Christian'): 1, ('2025', 'Fresno State', 'Southern'): 1, ('2025', "Hawai'i", 'Portland State'): 1, ('2025', 'South Florida', 'South Carolina State'): 1, ('2025', 'Virginia Tech', 'Wofford'): 1, ('2025', 'Central Michigan', 'Wagner'): 1, ('2025', 'Ohio', 'Gardner-Webb'): 1, ('2025', 'San José State', 'Idaho'): 1, ('2025', 'Akron', 'Duquesne'): 1, ('2025', 'Jacksonville State', 'Murray State'): 1, ('2025', 'Georgia Southern', 'Maine'): 1, ('2025', 'Missouri State', 'UT Martin'): 1, ('2025', 'LSU', 'SE Louisiana'): 1, ('2025', 'Utah State', 'McNeese'): 1, ('2025', 'Texas State', 'Nicholls'): 1, ('2025', 'Miami (OH)', 'Lindenwood'): 1, ('2025', 'Western Michigan', 'Rhode Island'): 1, ('2025', 'NC State', 'Campbell'): 1, ('2025', 'Oregon State', 'Lafayette'): 1, ('2025', 'Ole Miss', 'The Citadel'): 1, ('2025', 'Kentucky', 'Tennessee Tech'): 1, ('2025', 'Texas A&M', 'Samford'): 1, ('2025', 'Alabama', 'Eastern Illinois'): 1, ('2025', 'Auburn', 'Mercer'): 1, ('2025', 'Clemson', 'Furman'): 1, ('2026', 'Kennesaw State', 'West Georgia'): 1, ('2026', 'UCF', 'Bethune-Cookman'): 1, ('2026', 'Buffalo', 'UAlbany'): 1, ('2026', 'Delaware', 'Merrimack'): 1, ('2026', 'Minnesota', 'Eastern Illinois'): 1, ('2026', 'Missouri', 'Arkansas-Pine Bluff'): 1, ('2026', 'Utah', 'Idaho'): 1, ('2026', 'Purdue', 'Indiana State'): 1, ('2026', 'Georgia State', 'North Carolina A&T'): 1, ('2026', 'Kansas', 'Long Island University'): 1, ('2026', 'Army', 'Bryant'): 1, ('2026', 'UConn', 'Lafayette'): 1, ('2026', 'Syracuse', 'New Hampshire'): 1, ('2026', 'Bowling Green', 'Tarleton State'): 1, ('2026', 'Air Force', 'Duquesne'): 1, ('2026', 'Kentucky', 'Youngstown State'): 1, ('2026', 'Iowa State', 'Southeast Missouri State'): 1, ('2026', 'Temple', 'Rhode Island'): 1, ('2026', 'Georgia', 'Tennessee State'): 1, ('2026', 'North Dakota State', 'Fordham'): 1, ('2026', 'Navy', 'Towson'): 1, ('2026', 'Tennessee', 'Furman'): 1, ('2026', 'UTSA', 'UT Rio Grande Valley'): 1, ('2026', 'Charlotte', 'The Citadel'): 1, ('2026', 'App State', 'Maine'): 1, ('2026', 'Arkansas', 'North Alabama'): 1, ('2026', 'Southern Miss', 'Alcorn State'): 1, ('2026', 'Old Dominion', 'Norfolk State'): 1, ('2026', 'Georgia Southern', 'Charleston Southern'): 1, ('2026', 'South Alabama', 'SE Louisiana'): 1, ('2026', 'Texas Tech', 'Abilene Christian'): 1, ('2026', 'Utah State', 'Idaho State'): 1, ('2026', 'Rice', 'Houston Christian'): 1, ('2026', 'Kansas State', 'Nicholls'): 1, ('2026', 'Vanderbilt', 'Austin Peay'): 1, ('2026', 'Jacksonville State', 'Eastern Kentucky'): 1, ('2026', 'Middle Tennessee', 'Murray State'): 1, ('2026', 'Louisiana Tech', 'Northwestern State'): 1, ('2026', 'Virginia Tech', 'VMI'): 1, ('2026', 'Louisiana', 'Lamar'): 1, ('2026', 'Maryland', 'Hampton'): 1, ('2026', 'BYU', 'Utah Tech'): 1, ('2026', 'Northwestern', 'South Dakota State'): 1, ('2026', 'New Mexico State', 'Mercyhurst'): 1, ('2026', 'San Diego State', 'Portland State'): 1, ('2026', 'Arizona', 'Northern Arizona'): 1, ('2026', 'Sacramento State', 'Mississippi Valley State'): 1, ('2026', 'Arizona State', 'Morgan State'): 1, ('2026', 'Miami', 'Florida A&M'): 1, ('2026', 'Louisville', 'Villanova'): 1, ('2026', 'NC State', 'Richmond'): 1, ('2026', 'Virginia', 'Norfolk State'): 1, ('2026', 'James Madison', 'Wagner'): 1, ('2026', 'Indiana', 'Howard'): 1, ('2026', 'Kent State', 'Wofford'): 1, ('2026', 'North Carolina', 'East Tennessee State'): 1, ('2026', 'Liberty', 'Gardner-Webb'): 1, ('2026', 'Central Michigan', 'Colgate'): 1, ('2026', 'Miami (OH)', 'Holy Cross'): 1, ('2026', 'West Virginia', 'UT Martin'): 1, ('2026', 'Ball State', 'Stony Brook'): 1, ('2026', 'Toledo', 'Central Connecticut'): 1, ('2026', 'Massachusetts', 'Sacred Heart'): 1, ('2026', 'Colorado', 'Weber State'): 1, ('2026', 'Akron', 'Robert Morris'): 1, ('2026', 'SMU', 'UC Davis'): 1, ('2026', 'Troy', 'Alabama State'): 1, ('2026', 'New Mexico', 'Mercyhurst'): 1, ('2026', 'Wyoming', 'Northern Colorado'): 1, ('2026', 'Florida', 'Campbell'): 1, ('2026', 'Western Michigan', 'Monmouth'): 1, ('2026', 'Cincinnati', 'Western Carolina'): 1, ('2026', 'Houston', 'Southern'): 1, ('2026', 'Northern Illinois', 'Illinois State'): 1, ('2026', 'Arkansas State', 'West Georgia'): 1, ('2026', 'Colorado State', 'Southern Utah'): 1, ('2026', 'Missouri State', 'Lindenwood'): 1, ('2026', 'South Carolina', 'Towson'): 1, ('2026', 'Wisconsin', 'Western Illinois'): 1, ('2026', 'Coastal Carolina', 'Fordham'): 1, ('2026', 'TCU', 'Grambling'): 1, ('2026', 'Baylor', 'Prairie View A&M'): 1, ('2026', 'UTEP', 'Texas Southern'): 1, ('2026', 'San José State', 'Cal Poly'): 1, ('2026', 'Nevada', 'Montana State'): 1, ('2026', 'Oregon', 'Portland State'): 1, ('2026', 'Georgia Tech', 'Mercer'): 1, ('2026', 'Boston College', 'Maine'): 1, ('2026', 'Illinois', 'Southern Illinois'): 1, ('2026', 'California', 'Wagner'): 1, ('2026', 'Massachusetts', 'Stonehill'): 1, ('2026', 'Washington State', 'Duquesne'): 1, ('2026', 'Iowa', 'Northern Iowa'): 1, ('2026', 'UL Monroe', 'SE Louisiana'): 1, ('2026', 'Memphis', 'UT Martin'): 1, ('2026', 'Sam Houston', 'Nicholls'): 1, ('2026', 'South Florida', 'Delaware State'): 1, ('2026', 'Oklahoma State', 'Murray State'): 1, ('2026', 'Nebraska', 'North Dakota'): 1, ('2026', 'Washington', 'Eastern Washington'): 1, ('2026', 'Tulsa', 'East Texas A&M'): 1, ('2026', 'Boise State', 'South Dakota'): 1, ('2026', 'Oregon State', 'Montana'): 1, ('2026', 'Rutgers', 'Howard'): 1, ('2026', 'Pittsburgh', 'Bucknell'): 1, ('2026', 'Eastern Michigan', 'Lindenwood'): 1, ('2026', 'Florida State', 'Central Arkansas'): 1, ('2026', 'Buffalo', 'Robert Morris'): 1, ('2026', 'Ohio', 'Stonehill'): 1, ('2026', 'Marshall', 'Gardner-Webb'): 1, ('2026', 'Duke', 'William & Mary'): 1, ('2026', 'East Carolina', 'North Carolina Central'): 1, ('2026', 'Texas State', 'Incarnate Word'): 1, ('2026', 'Florida International', 'Long Island University'): 1, ('2026', 'Western Kentucky', 'Mercyhurst'): 1, ('2026', 'North Texas', 'Houston Christian'): 1, ('2026', 'UAB', 'Samford'): 1, ('2026', 'Florida Atlantic', 'Texas Southern'): 1, ('2026', 'LSU', 'McNeese'): 1, ('2026', 'Clemson', 'Charleston Southern'): 1, ('2026', 'Texas A&M', 'The Citadel'): 1, ('2026', 'Stanford', 'Elon'): 1, ('2026', 'Wake Forest', 'Merrimack'): 1, ('2026', 'Ole Miss', 'Wofford'): 1, ('2026', 'Mississippi State', 'Tennessee Tech'): 1, ('2026', 'Alabama', 'Chattanooga'): 1, ('2026', 'Auburn', 'Samford'): 1}
neutral91={('2025-10-05', 'CLE', 'MIN'), ('2025-02-09', 'PHI', 'KC'), ('2026-09-27', 'DAL', 'BAL'), ('2026-11-08', 'ATL', 'CIN'), ('2025-01-13', 'LA', 'MIN'), ('2023-10-08', 'BUF', 'JAX'), ('2025-10-19', 'JAX', 'LA'), ('2025-11-09', 'IND', 'ATL'), ('2026-10-11', 'JAX', 'PHI'), ('2026-10-18', 'JAX', 'HOU'), ('2024-10-20', 'JAX', 'NE'), ('2021-09-12', 'NO', 'GB'), ('2022-02-13', 'CIN', 'LA'), ('2022-11-21', 'ARI', 'SF'), ('2024-11-10', 'CAR', 'NYG'), ('2022-10-02', 'NO', 'MIN'), ('2022-10-09', 'GB', 'NYG'), ('2026-02-08', 'NE', 'SEA'), ('2026-10-04', 'WAS', 'IND'), ('2024-02-11', 'KC', 'SF'), ('2024-10-06', 'MIN', 'NYJ'), ('2026-10-25', 'NO', 'PIT'), ('2025-09-05', 'LAC', 'KC'), ('2024-10-13', 'CHI', 'JAX'), ('2023-10-01', 'JAX', 'ATL'), ('2021-10-10', 'ATL', 'NYJ'), ('2023-02-12', 'PHI', 'KC'), ('2026-11-22', 'SF', 'MIN'), ('2026-09-10', 'LA', 'SF'), ('2025-10-12', 'NYJ', 'DEN'), ('2026-11-15', 'DET', 'NE'), ('2022-11-13', 'TB', 'SEA'), ('2025-11-16', 'MIA', 'WAS'), ('2023-11-05', 'KC', 'MIA'), ('2021-10-17', 'JAX', 'MIA'), ('2024-09-06', 'PHI', 'GB'), ('2023-11-12', 'NE', 'IND'), ('2025-09-28', 'PIT', 'MIN'), ('2023-10-15', 'TEN', 'BAL'), ('2022-10-30', 'JAX', 'DEN'), ('2022-11-20', 'BUF', 'CLE')}

leagues91={100:'NFL',101:'FBS',102:'FCS'}
limits91=[('Passing yards',200),('Passing yards',250),('Passing TDs',2),('Rushing yards',50),('Rushing yards',75),('Receiving yards',40),('Receiving yards',60),('Receptions',4)]
def parts91(db,g):
 out={'H':{},'A':{}}
 for side,pid,name,raw in db.execute('select side,player_id,name,stats from player_stats where game=?',(g,)):
  z=json.loads(raw)
  if not any(k in z for k in ('Att','Carries','Rec','Targets','Cmp')):continue
  try:a,b,c,d,t,u,v,w=[float(z.get(k,0) or 0) for k in ('PassY','PassTD','RushY','RecY','Rec','Att','Carries','Targets')]
  except ValueError:continue
  if max(t,u,v,w)>0:out[side][pid]=(name,[a,a,b,c,c,d,d,t],[u,v,max(t,w)])
 return out
def state91():
 return collections.defaultdict(float),collections.defaultdict(list),collections.defaultdict(list)
def reset91(state,l):
 elo,hist,players=state
 for t in elo:elo[t]*=.70 if l==100 else .52
 players.clear()
def team91(state,d,h,o,neutral,cross):
 elo,hist,_=state
 def features(t):
  rows=hist[t][-16:];n=len(rows)
  return [elo[t]/100,min(16,d-rows[-1][0]) if n else 10,n]+[sum(r[j] for r in rows[-k:])/(min(k,n)+3) for k in (4,16) for j in (1,2,3,4)]
 a,b=features(h),features(o)
 return [u-v for u,v in zip(a,b)]+[u+v for u,v in zip(a,b)]+[float(neutral),cross]
def base91(l,x):
 diff=x[0]*100+(0 if x[-2] else 45)+x[-1]*300
 return [sigmoid(diff*math.log(10)/400),diff/(30 if l==100 else 20),(45 if l==100 else 52)+x[19]/2]
def update91(state,l,d,h,o,x,y,neutral,cross,boxes):
 elo,hist,players=state
 ex=base91(l,team91(state,d,h,o,neutral,cross))[0]
 delta=(22 if l==100 else 32)*((.5 if x==y else int(x>y))-ex)
 for side,t,opp,sign in [('H',h,o,1),('A',o,h,-1)]:
  hist[t].append((d,max(-42,min(42,sign*(x-y))),x+y-(45 if l==100 else 52),elo[opp]/100,sign*((x>y)-.5)))
  players[t].append(boxes[side])
 elo[h]+=delta;elo[o]-=delta
def player91(state,h,o,x):
 for side,t in [('H',h),('A',o)]:
  recent=state[2][t][-10:]
  for pid in sorted({p for b in recent[-2:] for p in b}):
   rows=[b[pid] for b in recent if pid in b]
   if len(rows)<3:continue
   for j,(_,limit) in enumerate(limits91):
    k=0 if j<3 else 1 if j<5 else 2
    uses=[r[2][k] for r in rows]
    if mean(uses[-3:])<[10,4,2][k]:continue
    v=[r[1][j] for r in rows];n=len(v);a=mean(v);hits=sum(u>=limit for u in v)
    z=[(hits+1)/(n+2),math.log((hits+.5)/(n-hits+.5)),n,n/len(recent),mean(uses),mean(uses[-3:]),a,mean(v[-3:]),v[-1],mean([(u-a)**2 for u in v]),int(side=='H'),x[0]*(1 if side=='H' else -1),x[19],x[-1]*(1 if side=='H' else -1)]
    yield side,pid,rows[-1][0],j,z
def rows91(db,l):
 return list(db.execute('select g.season,g.day,g.id,g.home,g.away,g.h,g.a,t.stats from games g left join team_stats t on t.game=+g.id and t.side=char(72) where g.league=? order by g.day,g.id',(l,)))
def flags91(l,s,d,h,o,raw):
 neutral=str(json.loads(raw or '{}').get('Neutral','')).lower()=='true'
 if l==100:neutral=(d,h,o) in neutral91
 return neutral,cross91.get((s,h,o),0) if l==101 else 0

def schedule91(day,college):
 y=day.year-int(day.month<4)
 rows=monitor.wide91(y) if college else monitor.stream('https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv')
 seen=set()
 for r in rows:
  if r['season']!=str(y) or r['game_id'] in seen:continue
  try:
   if college:
    a,b=r['home_division'],r['away_division']
    if {a,b}-{'fbs','fcs'} or r['completed'].lower()=='true' or r['start_time_tbd'].lower()=='true' or r.get('status') not in ('','STATUS_SCHEDULED','STATUS_PRE_GAME'):continue
    l=101 if 'fbs' in (a,b) else 102;cross=int(a=='fbs')-int(b=='fbs')
    tip=parse83(r['start_date']);neutral=r['neutral_site'].lower()=='true'
   else:
    if r['home_score'] or r['away_score'] or r['game_type']=='PRE':continue
    tip=datetime.datetime.fromisoformat(r['gameday']+'T'+r['gametime']).replace(tzinfo=east83)
    l=100;neutral=r['location']=='Neutral';cross=0
   if tip.tzinfo is None or tip.astimezone(east83).date()!=day or tip<=utc83():continue
   seen.add(r['game_id'])
   local96.weather=' '.join(str(r.get(k) or '') for k in ('roof','weather','wind_speed','weather_description')).strip()
   if str(r.get('wind','')).isdigit():local96.weather+=' '+str(r['wind'])+' mph'
   yield l,r['game_id'],tip,r['home_team'],r['away_team'],neutral,cross
  except (ValueError,KeyError,TypeError):continue
def fit91(w,x):
 return w[0]+sum(a*b for a,b in zip(w[1:],x))
def save91(db,c,day,l,uid,start,h,o,neutral,cross):
 if start<=utc83() or not retry96(c,l,uid,start.isoformat()) and c.execute('select 1 from forecasts89 where league=? and uid=?',(l,uid)).fetchone():return
 if l!=100 and c.execute('select 1 from forecasts89 where league in (101,102) and league!=? and uid=?',(l,uid)).fetchone():return
 state=state91();history=[r for r in rows91(db,l) if r[1]<str(day)]
 if not history or (day-datetime.date.fromisoformat(history[-1][1])).days>42:raise ValueError('Sync football · archive is stale')
 season=str(day.year-int(day.month<4))
 for s,group in itertools.groupby(history,key=lambda r:r[0]):
  reset91(state,l)
  for date,batch in itertools.groupby(group,key=lambda r:r[1]):
   for _,_,i,a,b,x,y,raw in batch:
    boxes=parts91(db,i) if s==season and ({h,o}&{a,b}) else {'H':{},'A':{}}
    update91(state,l,datetime.date.fromisoformat(date).toordinal(),a,b,x,y,*flags91(l,s,date,a,b,raw),boxes)
 if history[-1][0]!=season:reset91(state,l)
 if not cross and (not state[1][h] or not state[1][o]):raise ValueError('Unmatched team · '+h+' / '+o)
 z=team91(state,day.toordinal(),h,o,neutral,cross);base=base91(l,z);models=weights91[l];scores=[]
 for k in range(3):
  w=models[k][0];scores.append(base[k] if not w else sigmoid(fit91(w,z)) if k==0 else fit91(w,z))
 players={}
 for side,pid,n,j,v in player91(state,h,o,z):
  w=models[3+j][0];p=sigmoid(fit91(w,v)) if w else v[0]
  if str(j) in cal97[l]:
   bounded=max(.001,min(.999,p));p=sigmoid(cal97[l][str(j)]*math.log(bounded/(1-bounded)))
  item=players.setdefault((side,pid),[side,pid,n,v[2],[]])
  if j in (1,4,6) and item[-1]:p=min(p,item[-1][-1][1])
  item[-1].append([j,p])
 for v in players.values():unify103(l,v)
 scores[0]=match99(db,c,l,day,h,o,scores[0],neutral,cross)
 stamp=utc83()
 if stamp>=start or stamp.astimezone(east83).date()!=day or monitor.pause.is_set():return
 body=[scores,list(players.values()),neutral,cross,sigmoid(fit91(models[0][-1],z))]
 with c:c.execute('insert or ignore into forecasts89 values(?,?,?,?,?,?,?,?,null)',(l,uid,str(day),start.isoformat(),stamp.isoformat(),h,o,json.dumps(body)))
 close96(c,l,uid,start.isoformat(),day,h,o,body)
def grade91(db,c,l):
 for uid,day,h,o,raw in list(c.execute('select uid,day,h,o,raw from forecasts89 where league=? and result is null',(l,))):
  row=db.execute('select id,h,a from games where league=? and day=? and home=? and away=?',(l,day,h,o)).fetchone()
  if not row:continue
  i,x,y=row;(p,m,t),players,neutral,cross,q=json.loads(raw);actual=parts91(db,i)
  errors=collections.defaultdict(list);missing=0
  for side,pid,name,n,ps in players:
   if min(map(len,actual.values()))<4 or pid not in actual[side]:missing+=1;continue
   for j,v in ps:errors[str(j)].append((v-int(actual[side][pid][1][j]>=limits91[j][1]))**2)
  final=[None if x==y else int((p>=.5)==(x>y)),(p-int(x>y))**2,(q-int(x>y))**2,abs(m-x+y),abs(t-x-y),errors,missing]
  with c:c.execute('update forecasts89 set result=? where league=? and uid=? and result is null',(json.dumps(final),l,uid))
def poll91(db,c,day,college):
 leagues=(101,102) if college else (100,)
 for l in leagues:grade91(db,c,l)
 flags=collections.defaultdict(list);count=collections.Counter()
 try:
  for event in schedule91(day,college):
   l=event[0];count[l]+=1
   if monitor.pause.is_set() or off83.exists():return
   try:save91(db,c,day,*event)
   except Exception as ex:flags[l].append(str(ex)[:120])
 except Exception as ex:
  for l in leagues:flags[l].append('Schedule unavailable · '+str(ex)[:90])
 for l in leagues:
  msg=' · '.join(flags[l][:2]) or f'{count[l]} upcoming today'
  with c:c.execute('insert or replace into checks89 values(?,?,?)',(l,utc83().isoformat(),msg))
models92=[[[[], 4946, 0.24610528648842933, 0.24511748009084577, 0.551961180752123, 0.5564092195713708], [[0.7525540668796709, 0.2861885108868764, -0.066588338846198, 0.0012412161049897667, -0.016390242490333055, 0.0038367944970071123, -0.12556877832752256, -0.029164676094691505, 0.02211287118301632, -0.005723736300109238, -0.009166622186736143, 0.03358896712150641, -0.034689099604041804, 0.21795188113747382, -0.0285986412000979, 0.021853601854683352, 0.05760749926240548, -0.0015718445100259904, -0.009381268689565422, -0.009506905101174634, 0.0014931851428079024, -0.015122610805929271, 0.023549659890007513, -0.06583227567654923, -0.016183499920349904, 0.005607932367969658, 0.022857958730664485, 0.003687154959877959, 0.004940717023915297, -0.016709954225936626, 0.1639993665020872, -0.03620926974761999, 0.008522308179569985, -0.026997718054289653, -0.007829650309785106, -0.030973877163946385, 0.004007079384794327, -0.0037722100012829896, -0.005058179324941778, 0.008643670202076893, -0.003096354531745038, 0.0003176208905267741, 0.0062950509948484605, 0.0074332404363799814, 0.07409290330560081, -0.00791478077108351, 0.02589715195309382, -0.012988834351792898, -0.06613655590693478, -0.007631425222397518, 0.0013222971550111316, 0.0018402033143356336, -0.01096276161665444, 0.007612005396350216, -0.017659781722746192, 0.01664729503631826, -0.032911289963463305, 0.005135408884493991, 0.010874540308888795, -0.008069716019024066, 0.00420740273675093, -0.013410556872767347, -0.008026100323783696, -0.0053531843968622405], 4946, 0.24610528648842933, 0.2439957826611663, 0.551961180752123, 0.5624747270521634]], [[[], 4946, 3.4917716734364572, 3.5015275852596077, 0.06732713303679741, 0.0454913061059442], [[], 4946, 3.4917716734364572, 3.487922712097037, 0.06732713303679741, 0.05074807925596442]], [[[9.506018645335446, -0.04316377550721469, -0.10498460697971182, -0.005894149964063563, -0.03515913424464278, 0.030926260272406133, -0.1823130235379453, -0.02528742675382558, 0.01216402958557822, -0.021246305784881438, 0.005274327508636415, -0.019496940771979117, 0.031429907289494685, -0.0022110509456449755, -0.0009358482422959862, 0.018976367876470734, -0.15053520641728826, -0.03283983970165167, -0.04253639284002201, -0.03539386093283825, -0.001535004082646858, -0.05132982785425268, 0.00953550574084149, 0.08325900646258115, -0.001612079450784369, 0.039584080389116365, 0.02842894224060609, -0.04590505691474245, -0.01556671791550566, 0.05198296264602214, 0.02207119191001553, -0.10204961153716009, 0.06477629517948481, -0.020583875172467188, -0.04536536316611411, 0.6444321025677636], 4946, 3.6495653038510802, 3.56714323945616, 0.020218358269308533, 0.020218358269308533], [[9.32424096346765, -0.04198059083881439, -0.10923301534641901, -0.005911924468502299, -0.030683223465274672, 0.029107641309908762, -0.19406326768730078, -0.027533107438022578, 0.008183436449972417, -0.020449730432978368, 0.0008722661429291873, -0.016877331430177302, 0.026257051790129392, -0.004542210753147025, 0.0028052102633107827, 0.02221853103309408, -0.14951856650735143, -0.023735815935584825, 0.04300313379073641, -0.010055780156068644, -0.0008377284590210626, -0.04615675161805827, 0.002752345721678177, 0.08077929181565141, -0.000662381950516401, 0.03782971848279072, 0.03324442067113408, -0.040226954351578095, 0.012207677867669704, 0.02246805849257612, 0.004801519339519704, -0.1134307888064522, 0.07631021219877732, -0.0016887784050969462, -0.04478854956650368, 0.6139059673071635, -0.0022472368832418743, -0.0204688785017634, -0.0017746486295111541, -0.01423646371546151, 0.017331450830490838, 0.006003779012857922, 0.02633387887659347, -0.00045379509658899803, 0.01876354211756757, -0.003600813456377343, 0.04113143192690136, -0.008553821240704914, 0.0013135655820143502, -0.00024346451021613343, -0.006278872169229751, 0.003714042649924291, -0.022625876595348947, 0.0031999478059912493, 0.06937396171087015, 0.03234742081496758, 0.05811960271587397, 0.0106863353485941, -0.15573703440361794, 0.004716506025228673, 0.013077722778519794, 0.00013102289905574837, -0.04125619132035986, 0.0023476366539182327], 4946, 3.6495653038510802, 3.553026884706711, 0.020218358269308533, 0.020218358269308533]], [[[-1.5961883016575213, 0.015290833619066108, 0.10045743796076251, 0.003565531222821814, 0.06152777785205003, 0.36033614321758434, 0.012380426932805902, -0.2357663230372278, -0.0968728315496578, -0.020740453724626504, -0.00041120682390201715, 5.059757705598568e-05, 0.007452022169347611, -0.0707545459398785, 0.013375994908988555, 0.6304038170979396, 0.08182947257938028, -0.17167124513398074], 94723, 0.24363189123634083, 0.23859116048363715, 0.5808620926279784, 0.5924326721070912], [[-1.5536940351217763, 0.01586272724763991, 0.09496898062947028, 0.0037030351437511697, 0.06149985015915617, 0.3621936160776696, 0.012658465114925313, -0.24021561485125514, -0.057783053170268696, -0.010468914797257305, -0.00029500857739951896, 0.00040629158644674563, 0.004660640943942865, -0.05308796360933637, 0.01357134876693716, 0.6090570098515522, 0.08050154944652121, -0.1648628029274371, -0.0034837100614069525, -0.006558738602228722, -0.008019248028931307, -0.003985066819637144, -0.007722040870561246, 0.00859953258712783, 0.006016254573962935, 0.0032664206553798046, -0.05834411583977723, 0.009194255078244543, -0.00023770136186719863, 0.012066536219000699, -0.029514421630841628, 0.007199866058723093], 94723, 0.24363189123634083, 0.23826573328376646, 0.5808620926279784, 0.5932455686580873]], [[[-3.6698875382444847, 0.048099293418329574, 0.12481278356355083, 0.0039089186237774775, 0.09135246264601628, 0.3842573199906713, -0.023979480685289063, -0.22892545183012633, -0.11663076156229528, -0.005466193457776346, 0.0006390379868003892, 0.0037911722752632824, 0.009634760435072507, -0.18504575757160985, 0.02516228196147484, 0.8700850265661207, 0.05301540338480762, -0.21672344707532862], 94723, 0.15993633829709403, 0.15630472278511356, 0.8002913759065908, 0.8010198156730678], [[-3.6561104422932207, 0.04908919839489943, 0.11769397917463052, 0.0037509533469155254, 0.08941942138746448, 0.38590119467831296, -0.011962015490447054, -0.23601978725030145, -0.07496762788186381, 0.004348925834700305, 0.0008717664371072928, 0.004862418468523904, 0.006574761439894078, -0.22718732566020416, 0.02610936807636027, 0.881458491058108, 0.054020487875037715, -0.22719755383273788, -0.002927843170024355, -0.0006986627015682043, -4.701908269568262e-05, -0.0032960310297339497, -0.014463264717155384, 0.016012067822144545, 0.0038700830384053786, 0.00029278107273030706, -0.07780306562786574, 0.004326434359950874, 0.00351932111133301, 0.0009837103770941886, -0.027401710835616135, 0.016246406294739682], 94723, 0.15993633829709403, 0.15610480601983662, 0.8002913759065908, 0.8010198156730678]], [[[-2.479423327775349, 0.012100607689089007, 0.09941409707989012, 0.0038716335433814936, 0.06743890624057879, 0.3213836588320364, 0.21059469778808404, -0.06505185549201108, -0.11214931865111134, -0.0032647562410410293, 0.0006110259270592415, 0.004621106135953939, 0.013988527837130952, -0.5981307166138603, 0.09423691189606771, 0.21059469778808404, 0.027167139765344368, -0.05619845704635938], 94723, 0.22079873696371177, 0.21617580473470185, 0.6588790473274706, 0.6716953643782397], [[-2.46397338142596, 0.012512054636143646, 0.09431418192721926, 0.004373871268336054, 0.06957537773681982, 0.3194224020539737, 0.21708747782374355, -0.06726815205743428, -0.07239434057369386, 0.00712823245430751, 0.0006807922864064851, 0.005215692906258927, 0.01066324065645168, -0.6167522388110646, 0.09153024802187726, 0.21708747782374355, 0.02619894354938725, -0.05769208613554513, -0.004627114905182313, -0.006966223260172045, -0.00575048801262929, -0.005671324045777053, 0.0016033936827434365, 0.006475995038349812, -0.00918755538330845, 0.004724403708320053, -0.05518671753805294, 0.007608063303286041, 0.009499855135562358, -0.0010808942980597008, -0.015681316611476787, 0.009464782612145985], 94723, 0.22079873696371177, 0.2159231670717234, 0.6588790473274706, 0.671579236299526]], [[[-3.4478856803119595, -0.008993285704884725, 0.043055645358879076, 0.006921931486792327, 0.0393933782315095, 0.2582729495797645, -0.08667318247410255, 0.37012785654068614, -0.07001967769038771, 0.00950754506955023, 0.0005169706022868584, -0.004602015477750617, 0.014340229076750624, -0.3909332156964705, 0.22091763510972398, 2.273126479864931, 0.13762266331690207, -1.36591758926077], 94723, 0.09741339125624447, 0.0951515737609558, 0.8915047031871879, 0.8915152602852527], [[-3.477287246980579, -0.007991766747184166, 0.040671819193593695, 0.009008019947738855, 0.039747068053416296, 0.2530795316541607, -0.08124735282466594, 0.371051033406213, -0.03664199810628112, 0.01888658633128314, 0.0006202336216781737, -0.0034149035594079748, 0.010295064601835205, -0.16375521695814654, 0.2211434915721003, 2.058841744153126, 0.13702479702021733, -1.363071541856947, -0.007307456035582707, -0.004280956581653788, 0.022348300437571637, -0.004723668825978372, 0.034819893836854146, -0.0037045800040322848, -0.007809848710791925, 0.0036146569913891764, -0.06240429111704158, 0.012332782346215033, 0.013381903614449945, -0.029811532100323196, -0.0027123957855750406, 0.0065703068990100545], 94723, 0.09741339125624447, 0.09512672519156543, 0.8915047031871879, 0.8915152602852527]], [[[-2.29708710566896, -0.014776891763728917, 0.10313442845429839, 0.004331891422629929, 0.07285634782624702, 0.25575053306392287, 0.12140967449585582, 0.023730725185722838, -0.16795683308845805, -0.0046555505738742975, -7.793849866024053e-05, 0.0002548645212781724, 0.011441383116076237, 0.042463230261772414, 0.01787944554616618, 0.1854539404747764, 0.058518095064679365, 0.1687416780852324], 94723, 0.23013192247828637, 0.2247720591490121, 0.6316945198103945, 0.6454293043928085], [[-2.1837867011885925, -0.014852365979895168, 0.09658258150100638, 0.00530734377477872, 0.07375678631338234, 0.25426455819253835, 0.12103105683823931, 0.021403043362445563, -0.11509959811665592, 0.008056641620221938, 5.418759083357182e-05, 0.0021084211334929143, 0.006660242833460901, -0.014282039845940035, 0.027340454305911473, 0.21782818361411013, 0.05936548446015522, 0.14673488189791437, -0.005741530097314321, -0.004713812480528669, 0.008635128196190625, -0.01217919446497404, 0.002254634186536201, 0.0067699835723849305, 0.010063603091292693, 0.0018226718067520687, -0.07311587267001421, 0.010608902410810627, 0.011125187577527763, -0.0008629549990128759, 0.007777056511061947, 0.007952601416687166], 94723, 0.23013192247828637, 0.22450573723818149, 0.6316945198103945, 0.6458304741192741]], [[[-2.3395687338711424, -0.01349165570234788, 0.09078541372034038, 0.00464387988554451, 0.049294996512410684, 0.20642519409435398, 0.13579116988039527, 0.04157560175242248, -0.13566421030646256, -0.008390346358058885, 2.2221487756450193e-06, -0.002500248340629699, 0.011429775015655954, -0.3036318984096431, 0.057311663617470504, 0.6176723245657614, -0.0012687145004543856, -0.23087522995488738], 94723, 0.2038200284887036, 0.1991995333561157, 0.7149161238558746, 0.7195612470044235], [[-2.3101906128072693, -0.0134423353327263, 0.08515802449101606, 0.005518909352610046, 0.04909754043459468, 0.20431107605407897, 0.13874906134140225, 0.04024873769997633, -0.08808763589240923, 0.003286696964361071, 0.0001532758548146052, -0.0011937112224174764, 0.006977113361002929, -0.25451131296660895, 0.04974329840306586, 0.6400224408435055, -0.00028310658480937647, -0.2627851825857332, -0.00509099133681016, -0.004000717007270674, 0.0029121493588605716, -0.01199958216687686, 0.006605174510060706, 0.004806011991299823, 0.001332860643967182, 0.002821574536375691, -0.0636410194492626, 0.01178275371498938, 0.005792155065203025, -0.0027121391868996135, 0.011657378971810713, 0.008064369668422678], 94723, 0.2038200284887036, 0.1989887302973489, 0.7149161238558746, 0.7195190186121639]], [[[-2.0706762531813876, -0.03040267381209773, 0.010499567599946342, 0.002243416387738345, 0.040617280730938274, 0.02220755100565284, 0.16277229941585378, 0.14965831975809282, -0.1463688693141562, 0.0058738064289725065, -0.0007149877205426775, 0.0037435868258837175, 0.00436292398185687, -0.2727715267447388, 0.08468671565668608, 1.837161418886435, 0.16385625277130944, -0.43592765927905297], 94723, 0.19867323368419232, 0.19542474924932066, 0.7163518891926988, 0.7214826388522323], [[-2.0707206937782514, -0.031372067455350615, 0.006173903693412233, 0.003781334074606493, 0.04234145064656578, 0.021394864348803933, 0.16046873767160735, 0.1481389519778656, -0.10242615250081458, 0.016618366396851887, -0.0002947135944983266, 0.006362170122837257, -0.000184180248513845, -0.21990796140347987, 0.07798177874743048, 1.8425328223392332, 0.16372537543855692, -0.4586590891993503, -0.0034226029620768495, 0.004930073134718205, 0.0014415315170831344, -0.007530359698879575, 0.0024194440993178966, 0.017072353813284792, 0.0038946352373766912, -0.004105159516396044, -0.014788407507612683, -0.0010929214072616824, 0.004505137920763782, -0.023617829754341044, 0.18386670652455303, -0.004350664337636269], 94723, 0.19867323368419232, 0.19501218444613774, 0.7163518891926988, 0.721873251480633]], [[[-1.180418918093705, 0.12433374287737772, -0.045079863956497546, -0.0036099397790799494, 0.08851697131858383, -0.19719148586422114, 0.21828145393124715, 0.9995766501664839, 0.15372354545353192, 0.01210470071126812, -6.781826152589131e-05, -0.004222146950770806, -0.005729969842643, 0.6851802487556189, -0.10933878886318182, 0.9995766501664839, -0.022816182173797227, -0.39696567876639954], 94723, 0.2364238910121832, 0.2327672941448004, 0.6025886004455095, 0.6110342788974167], [[-1.2486532943119495, 0.12350966102538653, -0.035135268765411155, -0.003612703447625465, 0.08863804853797298, -0.19830323259362373, 0.21903658584213243, 1.0018329479557395, 0.08716453302867463, -0.002620666893695491, -0.0003697949232149029, -0.004674113585845509, -0.0016664892234600328, 0.6903156165994905, -0.10461670082290164, 1.0018329479557395, -0.02362591412111352, -0.40152015105983235, 0.004316673747023043, 0.003091419563793397, 0.007202602472892539, -0.0035645646821912944, 0.003665053088995871, -0.010128034157314631, -0.00718510560024952, 0.002263389341780387, 0.10899031086379186, -0.0142843396579314, 0.017770987602116775, -0.022838978583944698, 0.0025808014570424054, -0.009450811807136321], 94723, 0.2364238910121832, 0.23189159308470683, 0.6025886004455095, 0.6138952524730003]], [[[-4.400500862901194, -0.26720623940314003, -0.10995764910927434, 0.00875533410226404, -0.06219157932229787, 0.002556072195147675, 0.026529399050672572, -0.011814590912637058, 0.0055305274483349745, 0.0561932348484967, 0.04523355854186586, 0.22790143196483748, -0.02862437066794211, 0.09228779788716766, -0.057515405615585394, -0.012985499397004647, -0.003865573200159986, -0.17429434776226663, -0.023205531938790953, 0.0010928685758170578, 0.05409473691587711, 0.015248477212700031, -0.02064677325579941, -0.05710348139451543, 0.001735010607292172, -0.04940655797873966, 0.03354348923175972, -0.04716080749700762, -0.015576111370522608, -0.05495961041223236, 0.009301760693084027, 0.01224238917275444, 0.04508295593489201, 0.268976513053774, -0.011234957373881648, -0.009367529097685018, 0.17220750063453524, 0.040195359849185014, 0.0090287382114345], 8987, 0.20283173868683932, 0.19553497653415175, 0.6972293312562591, 0.7090241459886503]], [[[-5.025908782068079, -0.24126317888669951, -0.08071091519727923, 0.008210098396188442, -0.068808991931557, 0.00649552896771591, 0.003482241245691875, 0.0034512304510186664, 0.0003255092443115593, -0.03239494125888053, 0.037417271737741516, 0.2561121853908439, -0.030951350043960504, 0.04891434460356918, -0.07132518553604154, 0.04740463637478521, 0.0014426496634725556, -0.16992965757679038, -0.039181551716602606, -0.0011826668668723109, 0.03768779269343015, 0.028029182680919182, 0.02162739044866252, -0.03626112201109498, -0.0005924986411103347, -0.0692209110061036, 0.0353225024753068, -0.026460538092277035, -0.007382767889642344, -0.2167752833939077, -0.0708269229870521, 0.0320290218331841, 0.02293925227832911, 0.2919642952767551, 0.16117108254881957, 0.01632185126477816, 0.1778372816400727, 0.0632774116887985, 0.00012000600803827335], 8987, 0.21488118372306445, 0.20618258164691233, 0.6528318682541449, 0.6764214977189273]], [[[-1.2125093152999102, -0.23128998169268017, -0.09068812974805408, 0.007556469780221207, -0.1405718588585396, 0.014404778852844247, 0.030545609742856923, -0.026399954195470244, 0.013390834930918206, 0.05433924977562177, 0.04825051635231196, 0.14671798308581105, 0.01459464632933166, 0.006597228997903727, 0.04530477594405508, -0.1460541225387001, 0.04322334789337381, -0.18185141858536505, -0.09220734921596312, -0.0023830419488525137, 0.02877014728841677, 0.01227051212680519, -0.04306970611115209, 0.07471960300850951, -0.03054825930892649, -0.06318680249635028, 0.00794991762675277, 0.010609278073001544, 0.02603956917221132, -0.087770619953388, 0.016901590328094747, -0.08674904194589324, -0.08403874755675252, 0.040560925529049746, -0.344724962562368, 0.0777291036654916, 0.03707047259813427, 0.020405763235002244, -0.0007647817764932665], 8987, 0.19624752587920272, 0.18470872615059758, 0.7201513296984533, 0.7323912317792367]], [[[-1.2216645228232332, 0.10914587173566809, 0.18011449293440368, -0.013615880421700255, -0.02609461415550594, 0.003878790053878861, -0.0039294379688844866, -0.0006938460018315592, 0.027369169705907984, 0.03263464296905352, 0.014170429968592808, -0.15987755022887687, 0.03931593339721996, 0.025174137612540372, 0.008288502746470064, 0.04927593647830189, 0.02362482266071455, 0.11813240768377632, 0.0467812293210965, 0.0007116078928792822, -0.02466941605894671, -0.002303692948179654, -0.10026739166585412, -0.011453967215118809, 0.023968696131443267, -0.0013082325639386227, -0.02282986098313208, 0.03526692207933209, -0.011788270984393081, 0.19507527907256064, -0.08255108798502005, 0.06854981463593976, 0.013451738858913945, -0.014709426840923032, -0.7659290078232581, 0.12883721308925145, 0.21220279318375887, -0.014252594641451953, -0.0156807258125108], 8987, 0.24869599585495236, 0.23867015585854082, 0.5555802826304662, 0.5868476688550128]]]
keys92={665622: 'medil002', 657675: 'martr008', 670623: 'parei001', 680963: 'wilsc005', 518858: 'jonen001', 542963: 'branr002', 553993: 'suare001', 690291: 'jungj002', 673357: 'robel002', 605131: 'barna001', 553882: 'narvo001', 694378: 'gonzj004', 669432: 'roget003', 672335: 'perec004', 665052: 'conig001', 806956: 'salae002', 665001: 'kellt002', 664076: 'cleag001', 676664: 'searj001', 621011: 'schrm001', 660644: 'brujv001', 595981: 'heins001', 663330: 'jonej007', 666018: 'aranj001', 678495: 'rodrr010', 679883: 'avill002', 693049: 'colao001', 668709: 'bledj001', 664119: 'allea001', 656550: 'holmg001', 601713: 'piven001', 641924: 'nottj001', 681198: 'rumft001', 621020: 'swand001', 681082: 'stotb001', 593160: 'merrw001', 621249: 'unded001', 676106: 'hance001', 656657: 'loguz001', 680728: 'delca001', 665625: 'pegue001', 457727: 'maybc001', 671218: 'ramoh002', 595191: 'eickj001', 571656: 'farmb001', 801403: 'dollc001', 669935: 'alexa001', 534606: 'lamar001', 622251: 'stauj001', 614179: 'ruizj001', 547180: 'harpb003', 594694: 'difow001', 672960: 'okamk001', 680418: 'cropt001', 621016: 'cuasj001', 663494: 'torrb001', 696135: 'watsk001', 642715: 'adamw002', 605113: 'ahmen001', 516416: 'seguj002', 696070: 'rojak001', 462101: 'andre001', 663804: 'kowaj001', 546318: 'herro001', 596115: 'stort001', 647304: 'naylj001', 664092: 'popps001', 702070: 'camen001', 543056: 'could001', 445276: 'jansk001', 595879: 'baezj001', 669169: 'heasj001', 596146: 'keplm001', 519299: 'sogae001', 572138: 'singj001', 678877: 'noelj001', 683021: 'stefm001', 656756: 'montj004', 606299: 'peraj003', 671739: 'harrm004', 645261: 'alcas001', 800049: 'mazua001', 691185: 'acosm002', 663698: 'bartj003', 691777: 'muncm002', 691723: 'mayoc001', 592192: 'canhm001', 694462: 'waldh001', 592826: 'velav001', 665665: 'sanmr001', 693306: 'sabaa001', 544369: 'gregd001', 680689: 'richl001', 596071: 'peted001', 669854: 'blanr001', 683737: 'buscm003', 691788: 'mackj001', 642152: 'trivl001', 621005: 'lopet001', 686218: 'sheee001', 518516: 'bumgm001', 641540: 'dunnd001', 594777: 'calhk001', 664023: 'happi001', 592626: 'pedej001', 660670: 'acunr001', 681517: 'leahk001', 665750: 'tavel001', 681347: 'burrm001', 669276: 'lee-d005', 665877: 'fermj001', 608671: 'jankt001', 694335: 'svanm001', 660906: 'peref002', 680862: 'maciw001', 608336: 'gallj002', 702885: 'perdc001', 700242: 'sweet001', 676946: 'battm001', 681987: 'eaton001', 664028: 'kennb001', 677347: 'parik002', 596103: 'slata001', 434671: 'sanca004', 444482: 'perad001', 805346: 'rossb002', 572287: 'zunim001', 605244: 'garca006', 623168: 'heint001', 672710: 'contr001', 666165: 'sabob001', 669084: 'halld004', 682997: 'callt001', 657571: 'fergc001', 643396: 'kinei001', 554430: 'wheez001', 607219: 'romas001', 669087: 'huffs001', 456781: 'solad001', 641856: 'mckib001', 686490: 'edenc001', 657011: 'stokt001', 641582: 'fostm001', 674370: 'bidoo001', 641703: 'honeb001', 595978: 'hedga001', 669684: 'murpc001', 602922: 'rondj002', 643524: 'schwf001', 678246: 'vargm001', 666397: 'julie001', 656685: 'martb002', 680776: 'duraj001', 626929: 'thorl002', 448179: 'hillr001', 680577: 'keird001', 646240: 'dever001', 692585: 'ferny001', 659275: 'lamed001', 676679: 'vazql001', 670231: 'ravej001', 703601: 'clarm004', 493472: 'campe001', 693686: 'miles001', 678391: 'vivaj001', 666154: 'kaufk001', 622088: 'antot001', 596129: 'voged001', 664192: 'luccj001', 674944: 'guens001', 506702: 'leons001', 502171: 'cobba001', 608372: 'sugat001', 687562: 'bennj003', 605233: 'fishd001', 806185: 'birdh001', 547989: 'abrej003', 502110: 'martj006', 676646: 'reksz001', 669289: 'espis001', 691785: 'mayem002', 677223: 'larsj001', 687529: 'mccrg001', 670092: 'broot002', 622491: 'castl003', 640492: 'azocj001', 687462: 'horws001', 647336: 'sorom001', 665650: 'fox-l001', 669459: 'nelsk001', 680777: 'jeffr002', 668338: 'millt003', 646242: 'diazj007', 669261: 'suwij001', 641470: 'collz001', 664042: 'lakit001', 453562: 'arrij001', 606162: 'ramiy001', 683357: 'caiso001', 643410: 'leitm002', 641680: 'heimj001', 676761: 'lopei001', 669395: 'coled003', 815589: 'davib007', 592663: 'realj001', 468504: 'chacj001', 690976: 'freea001', 682610: 'munor001', 691182: 'amada001', 694362: 'dunnb001', 595345: 'okers001', 607067: 'rea-c001', 666142: 'ragac001', 621199: 'bowmm001', 701675: 'churn001', 628338: 'hereg002', 694374: 'tawat001', 664045: 'eshet001', 656821: 'padlk001', 656849: 'peted003', 667727: 'walks001', 571927: 'matzs001', 666176: 'adelj001', 677594: 'rodrj007', 691740: 'susad001', 680757: 'kwans001', 677976: 'dobnr001', 606019: 'quire001', 547176: 'camad001', 518774: 'harvm001', 691441: 'menac001', 594311: 'gustj001', 545350: 'marij002', 571882: 'law-d001', 691720: 'karrk001', 664913: 'brows003', 664056: 'badeh001', 682729: 'clasj001', 677943: 'banfw001', 621389: 'blact002', 452678: 'cabra002', 664761: 'bohma001', 669622: 'benda001', 691023: 'walkj003', 687263: 'netoz001', 663366: 'burrb002', 595943: 'evanp001', 643230: 'braus002', 682877: 'britj004', 687765: 'spenm001', 701807: 'bengc001', 641343: 'bauej001', 683000: 'cornr002', 656484: 'grayt001', 456713: 'bushm001', 681146: 'bridj001', 642121: 'sulsc001', 572070: 'richg002', 666200: 'luzaj001', 533167: 'shoem001', 682987: 'jones002', 690984: 'halpp001', 658648: 'avilp001', 682073: 'hensd002', 676440: 'bibet001', 641302: 'alext001', 474463: 'andeb004', 663586: 'rilea001', 699912: 'fernj008', 592836: 'walkt004', 701487: 'ohl-p001', 696062: 'dotew001', 702358: 'lipst001', 622075: 'almoy001', 676720: 'romet001', 695684: 'rodre007', 621111: 'buehw001', 501303: 'adrie001', 649966: 'urial001', 547942: 'kim-k001', 657193: 'alvae001', 543699: 'roart001', 695578: 'woodj004', 605130: 'barls001', 664670: 'lopea005', 807726: 'peckj001', 488771: 'castj006', 623451: 'stepj002', 593590: 'rivaw001', 657061: 'tuckc001', 702056: 'yesat001', 656240: 'blews001', 676466: 'winkj003', 686826: 'jarvb001', 702273: 'schun001', 621438: 'taylt002', 661563: 'gil-l001', 664874: 'zavas001', 458015: 'vottj001', 501659: 'almoa001', 573186: 'strom001', 666120: 'andei001', 695549: 'jobej001', 678882: 'rafac001', 643446: 'mcnej002', 691406: 'camij001', 578570: 'querj001', 600303: 'lastt001', 502043: 'gibsk002', 660844: 'rival002', 622268: 'waltd002', 657108: 'white005', 595798: 'alanr001', 605397: 'musgj001', 676369: 'velan001', 694361: 'kleiw001', 642701: 'santd003', 672744: 'canaa001', 669721: 'danid001', 660162: 'moncy001', 677865: 'bruij001', 807712: 'keasl001', 691718: 'crowp001', 700270: 'diazy005', 606424: 'garcj006', 669062: 'mille002', 801501: 'furmn001', 488726: 'branm003', 682668: 'acunl001', 657649: 'koenj001', 596142: 'sancg002', 690928: 'dobbh001', 623211: 'brazh001', 688363: 'paulg001', 501381: 'pinem001', 543135: 'eovan001', 500871: 'escoe001', 669424: 'lambj003', 666159: 'mannm001', 680880: 'holmg002', 670770: 'friet001', 680885: 'schws001', 689200: 'meltj001', 641816: 'mahlt001', 670128: 'kohlt001', 663728: 'ralec001', 594798: 'degrj001', 641598: 'garvm001', 608384: 'willn001', 621512: 'nidot001', 682051: 'hillg002', 675656: 'smitk003', 665489: 'guerv002', 671117: 'baked003', 676477: 'whitg002', 674444: 'cruzs001', 665856: 'camaj002', 656364: 'deicg001', 694224: 'gonzg004', 543294: 'hendk001', 657508: 'baumm001', 807747: 'nishr001', 667498: 'duggr001', 621295: 'wittn001', 695336: 'saggt001', 682617: 'lucim001', 593423: 'montf001', 572955: 'johnp001', 670174: 'wincj001', 669022: 'gorem001', 690279: 'adamm003', 571945: 'mikom001', 669392: 'tayls003', 518397: 'alexs001', 656887: 'reids001', 643565: 'taucm001', 676475: 'burla001', 641820: 'manct001', 677161: 'kellz001', 666205: 'mullk001', 686930: 'barnm002', 592530: 'marmj001', 669374: 'hiurk001', 596019: 'lindf001', 682982: 'espid002', 668820: 'kranm001', 665839: 'valde002', 621002: 'robed004', 700363: 'smita001', 640459: 'navab001', 605612: 'casth001', 682927: 'simor002', 679845: 'loftn001', 686482: 'drisl001', 657247: 'okeeb001', 682171: 'murfp001', 670990: 'ramiy002', 608686: 'mayfj001', 694341: 'beckb001', 668933: 'ashcg001', 641927: 'oberb002', 642520: 'garag001', 592791: 'tailj001', 663399: 'waddb001', 669023: 'downj001', 660731: 'tejea001', 476595: 'luetl001', 683352: 'bratm001', 502481: 'dysoj001', 669920: 'alexj001', 665506: 'pachc001', 669456: 'biebs001', 643327: 'godlz001', 663550: 'cabbt001', 677960: 'weatr001', 677870: 'jimel003', 657514: 'bernb001', 502327: 'santh001', 493329: 'gurry001', 700246: 'willc002', 663436: 'martd006', 596059: 'odorr001', 695391: 'harrb002', 640449: 'frazc001', 671284: 'elkot001', 689672: 'thord001', 670370: 'youna003', 686563: 'cannj001', 641914: 'neuss001', 642727: 'alcas002', 622534: 'margm001', 670276: 'stevc001', 665620: 'garcd003', 660813: 'gratb002', 668873: 'kilic001', 621381: 'stram001', 694355: 'gentt001', 657024: 'swane001', 572228: 'voitl001', 657228: 'jewej001', 642020: 'robic003', 694208: 'ballm001', 474832: 'beltb001', 676625: 'bannr001', 429664: 'canor001', 594580: 'molls001', 657746: 'ryanj002', 663584: 'sengh001', 641712: 'hudsd002', 614177: 'reyef001', 657277: 'webbl001', 663947: 'holtt002', 595909: 'cavej001', 595928: 'curtj003', 668731: 'badda001', 686823: 'brenw002', 641505: 'davij007', 687637: 'beavd001', 542340: 'villj001', 682829: 'delae003', 502085: 'robed002', 656185: 'alleg002', 670712: 'brosm001', 701785: 'culpk001', 828599: 'spenl001', 676950: 'mackd001', 514888: 'altuj001', 663562: 'davin001', 458681: 'lynnl001', 680118: 'bland001', 595956: 'gallc001', 805123: 'bluba001', 542932: 'bertj001', 622065: 'youna002', 676428: 'hurtb001', 669137: 'alvaa002', 807739: 'andek002', 665862: 'chisj001', 663731: 'kaisc001', 656954: 'shefj001', 641585: 'franj006', 605548: 'zimmb001', 657424: 'gagem001', 545361: 'troum001', 676265: 'abboc001', 444489: 'pinam001', 663968: 'mangj001', 458731: 'gardb001', 457705: 'mccua001', 663546: 'hjels001', 605141: 'bettm001', 686554: 'dunno001', 642197: 'westj003', 686799: 'kochj001', 656458: 'gilbl001', 694175: 'leonp001', 628450: 'herny002', 543606: 'odorj001', 571735: 'haled001', 663556: 'mccls003', 695491: 'baezj002', 656305: 'chapm001', 666204: 'jimed002', 628317: 'maedk001', 457915: 'guerj002', 669397: 'allen002', 695238: 'wagnw001', 677649: 'durae002', 641312: 'andes002', 666129: 'garrb001', 543281: 'harrj002', 605242: 'fulmm001', 696149: 'chanb001', 686651: 'stoul001', 489334: 'stamc001', 669211: 'akink001', 666149: 'fitzt001', 641584: 'fralj001', 593528: 'bonij002', 621450: 'bolts001', 607043: 'nimmb001', 664029: 'mathm002', 686469: 'pasqv001', 669288: 'johnd006', 680684: 'hoglg001', 668678: 'gallz001', 687597: 'beckj003', 702193: 'morra003', 641851: 'mcgok002', 804636: 'tongj001', 676974: 'meyem001', 607430: 'andrj001', 676604: 'zubet001', 606992: 'haase001', 595777: 'profj001', 676116: 'nodar001', 687473: 'gustr001', 687941: 'gamba001', 663903: 'singb001', 572816: 'dickc002', 642731: 'estrt001', 666720: 'rodry002', 681293: 'arris001', 660620: 'arauj001', 593833: 'suerw002', 518876: 'kellm002', 685801: 'biggh001', 663837: 'vierm001', 645305: 'sanca009', 621008: 'degoa001', 680732: 'burks001', 670298: 'robek003', 682622: 'martn004', 678760: 'leone001', 621348: 'clays001', 681230: 'murrb001', 683003: 'jonej008', 682177: 'schnd002', 656555: 'hoskr001', 671213: 'casat001', 656541: 'hills005', 624431: 'trevj001', 669065: 'stowk001', 457759: 'turnj001', 664334: 'whita002', 656605: 'kellm003', 621028: 'newmk001', 687223: 'palmc001', 606993: 'hagej001', 690924: 'fulfb001', 453343: 'melam001', 664848: 'sandd004', 682998: 'carrc005', 656494: 'gusht001', 547943: 'ryu-h001', 656448: 'garrs003', 701656: 'hendl002', 642231: 'yacaj001', 595281: 'kierk001', 671936: 'macka001', 571466: 'barnt001', 677551: 'franw002', 680977: 'donob001', 643377: 'jax-g001', 690022: 'rittr002', 443558: 'cruzn002', 690997: 'mclen001', 656629: 'kopem001', 642203: 'widet001', 681526: 'lavab001', 701398: 'stews004', 663959: 'iveyt001', 594809: 'eatoa002', 685133: 'meckw001', 685126: 'eiseb001', 687362: 'gillc003', 694673: 'ortia001', 458708: 'tomlj001', 425784: 'river003', 592866: 'willt002', 608349: 'knebc001', 594577: 'mayem001', 453943: 'frazt001', 668881: 'greeh001', 660365: 'yangh001', 592144: 'bernw001', 672782: 'gomey002', 663630: 'mcker001', 623912: 'ramih004', 694738: 'roupl001', 663616: 'larnt001', 668942: 'rojaj001', 624428: 'fraza001', 676508: 'caspb001', 663941: 'beckt002', 683769: 'gaddh001', 691458: 'jordb002', 621453: 'duggs001', 425772: 'mathj001', 640464: 'stewk001', 663757: 'grist001', 695657: 'montc004', 527048: 'perem004', 669477: 'schmc003', 672582: 'zerpa001', 656024: 'perec005', 543521: 'mchuc001', 665861: 'rives002', 592789: 'syndn001', 669221: 'murps001', 642834: 'bermj001', 667690: 'stubc001', 622098: 'smitd009', 543760: 'semim001', 805808: 'mcgok003', 605200: 'daviz001', 682619: 'marto002', 687075: 'sprob001', 686797: 'lee-b002', 608328: 'dejoc001', 543305: 'hicka001', 669713: 'wesnh001', 699134: 'rodrb001', 815083: 'farrm001', 605452: 'rossj002', 543592: 'nolaa002', 521692: 'peres002', 543243: 'grays001', 669620: 'bassb002', 446653: 'lobaj001', 702474: 'parem002', 676801: 'mccoc001', 680232: 'wolfj001', 622766: 'diazm004', 622100: 'jonet005', 543807: 'sprig001', 607345: 'smitk002', 641829: 'martj009', 571912: 'maill001', 686613: 'browh001', 553869: 'diaze005', 543068: 'cronc002', 623323: 'bishb001', 663536: 'englt001', 571976: 'myerw001', 666181: 'bensw001', 666157: 'lodon001', 608566: 'marqg001', 670148: 'mondn001', 694346: 'gibst001', 670097: 'shorz001', 683770: 'robew002', 502706: 'holld003', 571800: 'hutcd001', 656457: 'gilbt001', 606132: 'tapir001', 664157: 'bergt001', 694646: 'mcdec001', 650633: 'kingm002', 455117: 'maldm001', 672695: 'perdg001', 598286: 'ramin003', 669003: 'mitcg001', 592332: 'gausk001', 657041: 'thoml002', 645302: 'roblv001', 460077: 'buted001', 600869: 'candj002', 682663: 'ramia004', 669438: 'englm001', 676724: 'younj003', 678868: 'yeane001', 805779: 'wilsj006', 640462: 'puk-a001', 682183: 'avand001', 475582: 'zimmr001', 680570: 'rodrg003', 683734: 'vauga001', 664728: 'isbek001', 665155: 'maton001', 446372: 'klubc001', 701581: 'festd001', 622072: 'wooda002', 671286: 'rodrj009', 676070: 'amayj001', 681351: 'ohopl001', 665782: 'delol003', 546990: 'alfoa002', 657240: 'merrj001', 408234: 'cabrm001', 669450: 'hummc001', 695257: 'cookb002', 687064: 'younb001', 808967: 'yamay001', 687424: 'malda001', 685503: 'arihk001', 571657: 'farmk001', 813841: 'cox-j001', 595881: 'beedt001', 656794: 'newcs001', 665482: 'celeg001', 666971: 'gurrl001', 680897: 'nastn001', 571980: 'naqut001', 672640: 'lopeo001', 666213: 'welkc001', 656302: 'ceasd001', 669394: 'burgj001', 519242: 'salec001', 666931: 'olivj003', 671221: 'wated001', 621383: 'bankt001', 668874: 'henlb002', 594807: 'duvaa001', 656492: 'griff001', 641745: 'kellb003', 678225: 'bae-j001', 663853: 'gonzr003', 666197: 'kessg001', 680911: 'millo002', 669242: 'edmat001', 660636: 'castd004', 570666: 'cessl001', 642239: 'zastr001', 676914: 'schnd001', 702332: 'durbc002', 670032: 'lopen001', 664040: 'loweb001', 596001: 'junij001', 593576: 'nerih001', 467092: 'ramow001', 657248: 'ottog001', 445926: 'chavj001', 696100: 'goodh001', 608337: 'gioll001', 658668: 'olive001', 683227: 'freec003', 641796: 'locat001', 519455: 'zimmj003', 695670: 'fordh001', 665871: 'assaj001', 608700: 'plawk001', 694192: 'chouj001', 672569: 'campg001', 680694: 'bradk001', 665828: 'cabro002', 660294: 'tsuty001', 677951: 'wittb002', 476704: 'lowrj001', 623520: 'boted002', 605513: 'turns003', 608385: 'winkj002', 571431: 'adamm002', 456034: 'pricd001', 667725: 'tylek001', 621550: 'wisdp001', 668952: 'kreir001', 676979: 'crocg001', 571602: 'davim005', 687931: 'whisc001', 501981: 'davik003', 683363: 'wilkm002', 571918: 'marrd001', 663362: 'waldm003', 692225: 'campk002', 593958: 'rodre004', 621051: 'wilss002', 592351: 'grayj003', 695034: 'morrk001', 623507: 'lestj002', 592135: 'bedrc001', 668939: 'rutsa001', 572204: 'thomt002', 605280: 'holmc001', 700932: 'manzk001', 592450: 'judga001', 456501: 'cuetj001', 607732: 'stalj001', 680814: 'burdp001', 656271: 'burkb001', 663457: 'nootl001', 680723: 'rom-d001', 518934: 'lemad001', 622682: 'reyev001', 656388: 'dunaj001', 642545: 'barrj003', 656577: 'jacka002', 446334: 'longe001', 650496: 'mejij002', 671655: 'valeg001', 694671: 'langw001', 593871: 'polaj001', 680735: 'cox-a001', 518960: 'lucrj001', 596043: 'mengd001', 672386: 'kirka001', 608701: 'refsr001', 685410: 'battp001', 701305: 'dezez001', 572008: 'owinc001', 675650: 'mercm002', 808963: 'sasar001', 670224: 'misnk001', 656413: 'fairs001', 669467: 'palla001', 543228: 'gomey001', 689266: 'doddd001', 676059: 'westj002', 596295: 'gomba001', 664954: 'sullb001', 600301: 'mottt001', 608335: 'funkk001', 701162: 'malgb001', 642136: 'thaim001', 676220: 'elles001', 669302: 'gilbl002', 657656: 'laurr001', 669194: 'nelsr003', 607054: 'petej002', 663765: 'woodj003', 680802: 'weisr001', 666277: 'sorig001', 542583: 'aguij001', 594943: 'nealz001', 687066: 'yange001', 641432: 'calhw001', 683627: 'molia001', 676628: 'contm001', 606336: 'martl005', 805249: 'kempo001', 674681: 'plasm001', 687605: 'pinca001', 680739: 'windj002', 607259: 'martn002', 543351: 'jackj001', 801126: 'roddb001', 477132: 'kersc001', 612434: 'castm002', 668715: 'stees001', 452657: 'lestj001', 621035: 'taylc001', 541650: 'pereh001', 571510: 'boydm001', 695734: 'liled001', 807743: 'sulls002', 685301: 'gorsm001', 457708: 'uptoj001', 543548: 'milot001', 694025: 'reyef002', 625643: 'loper003', 686676: 'lee-k002', 694360: 'way-b001', 681715: 'hernh001', 656529: 'hents001', 543022: 'chatt001', 666198: 'kiebc001', 624647: 'gonzv001', 702284: 'younc005', 657088: 'wallf001', 621057: 'garzj001', 683079: 'marto003', 605540: 'woodb005', 685326: 'browm007', 592273: 'drurb001', 676480: 'garcj007', 676917: 'cavac001', 656412: 'faeda001', 669735: 'rodrc002', 663897: 'willl001', 666134: 'jonen002', 676684: 'vestw001', 663559: 'faltb001', 691002: 'moray001', 621545: 'remiz001', 641999: 'ray-c002', 681807: 'fry-d001', 641771: 'kuhlc001', 501625: 'alvaj003', 541600: 'tovaw001', 681962: 'caprv001', 641632: 'greec004', 663455: 'pilkk001', 474568: 'mercj002', 672275: 'bailp001', 671737: 'bradt002', 502042: 'archc001', 677587: 'roccb001', 669304: 'miraj002', 592206: 'castn001', 676424: 'betta001', 682227: 'willb003', 660730: 'rodre005', 805811: 'eldrb002', 650859: 'rengl001', 669701: 'smitj007', 666150: 'fletd003', 682243: 'millb004', 623485: 'gouda001', 800325: 'laral001', 813349: 'earlc001', 681810: 'warra003', 607074: 'rodoc001', 622569: 'reyep001', 650339: 'palaj002', 592567: 'morac001', 687282: 'rincg001', 670280: 'bednd001', 676617: 'obrir001', 671083: 'kennb002', 676356: 'deluj001', 688692: 'simpj002', 514917: 'hernc005', 671096: 'abboa001', 622379: 'castl004', 656548: 'hollj002', 664901: 'mendd002', 592879: 'wojca001', 664034: 'frant002', 663574: 'santt001', 642086: 'smitd008', 641512: 'delub001', 668676: 'plesz001', 641553: 'engea001', 675660: 'drohs001', 607461: 'beatm001', 501571: 'lagaj001', 643271: 'croon001', 670042: 'ralel001', 814430: 'callb001', 452027: 'albea001', 671106: 'allel003', 686948: 'baldd001', 669236: 'jackj002', 545341: 'gricr001', 592717: 'sanca006', 669911: 'toglm001', 572761: 'carpm002', 680730: 'parkm001', 542881: 'andet002', 546991: 'almoa002', 642028: 'rogej003', 703615: 'cabrj003', 666023: 'fermf002', 607468: 'blana002', 687312: 'hughg001', 608638: 'charj001', 655316: 'monaa001', 681508: 'gaspm001', 800050: 'delac001', 605154: 'brebj001', 608703: 'reynm003', 682052: 'lopej007', 669422: 'sauem001', 680736: 'wrobj001', 641645: 'guill001', 676391: 'cleme002', 596082: 'reedj005', 668974: 'handm001', 663378: 'szapt001', 660593: 'reyed002', 695076: 'lowdr001', 641394: 'brenj001', 656180: 'adamr004', 602074: 'dazay001', 687093: 'grisv001', 592863: 'willm007', 592229: 'coved001', 696136: 'wickj001', 663687: 'harrh002', 691019: 'teelk001', 700669: 'gracg001', 694203: 'guzmd002', 805347: 'jarvj001', 656847: 'peted004', 670456: 'hammj003', 630023: 'chiry001', 669357: 'gormn001', 670766: 'mccad002', 571578: 'corbp001', 641329: 'bakeb001', 807799: 'yoshm002', 682989: 'medev001', 642221: 'wongk002', 571771: 'herne001', 814005: 'blosj001', 528748: 'casth002', 673548: 'suzus001', 608723: 'votha001', 805300: 'marsj002', 670124: 'ollea001', 695490: 'arroe001', 643265: 'coopg002', 815873: 'keyss001', 506433: 'darvy001', 605421: 'perem005', 571788: 'holtb002', 660757: 'gonzo001', 641743: 'kay-a001', 680769: 'alexc001', 669461: 'libem001', 608360: 'okeyc001', 518617: 'diekj001', 519048: 'morem001', 656896: 'rivee001', 669352: 'thomb003', 688158: 'morgd001', 543432: 'lavar001', 444876: 'escoa003', 663697: 'indij001', 677956: 'hindr001', 543037: 'coleg001', 656537: 'hilld002', 682641: 'matol002', 699044: 'ullom001', 594965: 'poncd001', 593643: 'albeh001', 623437: 'topaj001', 548389: 'strir001', 676194: 'tetrj001', 605164: 'bundd001', 595284: 'knapa001', 656354: 'davia003', 691725: 'paina001', 814154: 'bands001', 570481: 'gonze004', 687952: 'encac001', 672820: 'sosal001', 502748: 'peacb001', 656716: 'mckiz001', 605204: 'davij006', 676812: 'mccuc001', 678011: 'seiga001', 668227: 'arozr001', 666915: 'dalbb001', 701719: 'samat001', 672478: 'diazj008', 686790: 'mcdot001', 609274: 'herne003', 669224: 'wella002', 647351: 'toroa001', 672851: 'adonj001', 605361: 'martn003', 591720: 'torrr001', 664041: 'davij008', 675986: 'smitc008', 675989: 'boltc001', 543768: 'shawt001', 456715: 'cainl001', 621566: 'olsom001', 543333: 'hosme001', 670084: 'heatn002', 689958: 'walta001', 643436: 'mcbrr001', 680664: 'valee003', 800311: 'fuend001', 695506: 'caglj001', 668843: 'capec001', 606192: 'hernt002', 668721: 'henrp001', 673962: 'jungj001', 570731: 'schoj001', 606466: 'martk001', 621219: 'milla003', 669398: 'workg001', 622092: 'zimmk001', 664337: 'yajum001', 669952: 'whitm004', 598265: 'bradj001', 663905: 'blant002', 608379: 'wachm001', 700842: 'rivee002', 681882: 'selbc001', 660688: 'ruizk001', 622772: 'cordj001', 690986: 'harrk001', 467827: 'parrg001', 678009: 'meadp001', 694212: 'basas001', 657141: 'yamaj001', 663629: 'smale001', 677954: 'grosj001', 545333: 'bauet001', 680742: 'bowlj001', 666211: 'tramt001', 669947: 'schoj002', 545343: 'headl001', 664074: 'poncc002', 621244: 'berrj001', 676044: 'seymb001', 687515: 'thomc005', 693459: 'fedkk001', 663855: 'hickj002', 502285: 'ladet001', 608371: 'simsl001', 674441: 'hurtj001', 677060: 'stevc002', 680686: 'grayj004', 679032: 'rojaj003', 664983: 'mccaj003', 664059: 'haggs001', 670156: 'mastm001', 665561: 'marcr001', 663656: 'tuckk001', 623454: 'anded003', 643289: 'dubom001', 502210: 'reddj001', 608331: 'friem001', 607374: 'tropn001', 682674: 'beriv001', 593428: 'bogax001', 572143: 'smitb005', 592348: 'goodn002', 668964: 'myert001', 676962: 'browb006', 642092: 'smitr005', 681885: 'lee-e001', 650347: 'madel001', 681481: 'carpk001', 669160: 'may-d003', 641447: 'castd003', 641943: 'palaj001', 446321: 'detwr001', 641658: 'hampg001', 476594: 'stocr001', 656186: 'altad001', 664199: 'clart003', 701542: 'warrw001', 677008: 'kjerh001', 678022: 'perkj001', 663662: 'camed001', 690916: 'fittr001', 643290: 'dunnj002', 683146: 'batyb001', 622168: 'munoy001', 660650: 'garcd004', 681460: 'baldb001', 695611: 'jumpg001', 669165: 'hurtk001', 687957: 'harrd003', 663609: 'bakel001', 807713: 'shawm002', 571710: 'givem001', 682653: 'bernw002', 642073: 'sherj001', 686894: 'wiemj001', 663734: 'neidn001', 699625: 'crooj001', 663460: 'bubik001', 692216: 'kayfc001', 650644: 'civaa001', 666464: 'encaj002', 448855: 'guerj003', 674841: 'alvaa003', 663978: 'paddc001', 666745: 'britj003', 802139: 'wethj002', 702275: 'ritcj001', 686668: 'doylb001', 673451: 'akiys001', 694359: 'kavan001', 670056: 'barac001', 676263: 'dreyj001', 621076: 'kaprj001', 623182: 'kivlp001', 571760: 'heana001', 656514: 'hasea001', 543475: 'lylej001', 686796: 'walsb001', 693645: 'schlc001', 592346: 'gonzc002', 664294: 'mored002', 687888: 'waltb002', 594986: 'ryank002', 605400: 'nolaa001', 678024: 'vasim001', 682119: 'jordl001', 672715: 'patil001', 814439: 'waldr001', 683679: 'rodrj010', 691181: 'rodre008', 806198: 'pratc001', 657434: 'ograb001', 502239: 'cahit001', 694514: 'thoms002', 669326: 'teodb001', 605346: 'lopej005', 623474: 'hergj001', 592261: 'deshd002', 650490: 'diazy001', 663845: 'rivaa001', 676840: 'peacm001', 453286: 'schem001', 664238: 'moord002', 691946: 'klasg001', 682928: 'abrac001', 425794: 'waina001', 683618: 'henre001', 690987: 'hassr002', 571970: 'muncm001', 666137: 'lee-k001', 668909: 'willg004', 693821: 'eldeb001', 641907: 'murpp001', 663992: 'lover001', 667670: 'rookb001', 668868: 'thomz002', 691587: 'peree004', 676571: 'poulp001', 672359: 'ornet001', 467793: 'santc002', 608678: 'leond003', 543594: 'nolis001', 642851: 'wynna001', 699024: 'bernl001', 642736: 'leybd001', 800048: 'messp001', 641857: 'mcmar001', 695600: 'jensc001', 669208: 'blisr001', 592622: 'paytm001', 686452: 'milld003', 570632: 'urenj001', 660604: 'ranga001', 677950: 'thoma004', 596847: 'choij001', 621563: 'wendj002', 663753: 'knehr001', 621433: 'philb002', 571946: 'mills001', 685299: 'gordt002', 702566: 'murpo001', 642423: 'sierm002', 686701: 'bergr001', 687134: 'blalb001', 643393: 'kempt001', 657585: 'garrr001', 519390: 'vogts001', 592390: 'hembh001', 667652: 'ralsj001', 671212: 'boylj001', 686751: 'johns003', 640461: 'pindc001', 664702: 'stram002', 669214: 'menec001', 689172: 'wiseb001', 519306: 'souzs001', 572122: 'seagk001', 689017: 'knacl001', 657756: 'seabc001', 691011: 'romod001', 592696: 'rosae001', 458676: 'lindj004', 570482: 'urshg001', 593372: 'martc006', 547173: 'lopec001', 686839: 'whitb002', 694819: 'misij001', 670541: 'alvay001', 669372: 'ginnj001', 502671: 'goldp001', 668804: 'reynb001', 665154: 'procf001', 694384: 'schan001', 488671: 'avila001', 656308: 'chavm001', 668984: 'leguc001', 668845: 'schua002', 663886: 'stept001', 804606: 'grifk003', 694371: 'troyt001', 650530: 'garcb001', 596133: 'weavl001', 666158: 'lux-g001', 673237: 'diazy004', 678394: 'bellb002', 663558: 'moraj003', 665161: 'penaj004', 640458: 'merco003', 694497: 'carte001', 670223: 'mervm001', 641741: 'katog001', 606157: 'aquia001', 642180: 'wadet002', 691799: 'taylg002', 516770: 'casts001', 665854: 'oviel001', 621458: 'riose001', 502054: 'phamt001', 518792: 'heywj001', 676534: 'faucc001', 592444: 'jonej006', 502179: 'espip001', 592761: 'smitc006', 607572: 'howas002', 667472: 'myerd001', 643348: 'hamic001', 676282: 'cantj002', 656976: 'smitp002', 571740: 'hamib001', 621311: 'dahld001', 607192: 'glast001', 671155: 'johni001', 678061: 'kerrr001', 664208: 'matop002', 542888: 'armss001', 641149: 'parsw001', 700337: 'quere001', 608718: 'suteb001', 670167: 'schrj001', 681806: 'wanta001', 543089: 'davit004', 622668: 'casti001', 677958: 'rockk001', 592325: 'gameb001', 687911: 'kingb001', 656234: 'birdj001', 592779: 'stewb001', 672779: 'marct001', 642165: 'vanmj001', 686765: 'sogan001', 542921: 'beckt001', 500743: 'rojam002', 663474: 'mcket001', 641355: 'bellc002', 672613: 'alfoe003', 702303: 'martr007', 672515: 'moreg001', 621043: 'corrc001', 613564: 'voslj001', 660261: 'fujis001', 676254: 'walkr001', 669674: 'longs002', 642708: 'rosaa003', 701538: 'merrj002', 595939: 'ellic001', 656686: 'martc009', 453527: 'kazms002', 607229: 'gselr001', 675512: 'meltt001', 675448: 'huntb003', 622608: 'senza001', 685744: 'corok001', 676596: 'flemj001', 668834: 'mcgee001', 605463: 'scott004', 680552: 'swagt001', 683155: 'estej001', 655889: 'rodrm001', 805904: 'colez001', 656568: 'hurss001', 664247: 'garlk001', 665966: 'narvc002', 668800: 'kniza001', 572041: 'polla001', 656970: 'smeld001', 679525: 'marsa001', 681584: 'villd001', 650391: 'jimee001', 673540: 'sengk001', 641684: 'hermm001', 669004: 'melem001', 657006: 'steej002', 488984: 'huntt002', 594988: 'sches001', 665759: 'rossr003', 665487: 'tatif002', 669203: 'burnc002', 622503: 'crisn001', 606303: 'payaj001', 571676: 'frans001', 663568: 'koles001', 571948: 'milnh001', 641541: 'duplj001', 668670: 'rogej004', 642100: 'speig001', 642376: 'yan-j001', 592288: 'emank001', 621559: 'morom001', 687551: 'gilbd001', 608348: 'kellc002', 650668: 'mejih001', 690953: 'abelm001', 663647: 'hayek001', 800600: 'kentj002', 689225: 'brieb001', 543308: 'hickj001', 686475: 'tolbt001', 681047: 'franc001', 518585: 'cruzf002', 518626: 'donaj001', 622110: 'duffm002', 680704: 'sandn001', 680755: 'fishb002', 663542: 'hudsb001', 475479: 'pheld001', 669742: 'halld003', 663624: 'mounr001', 672832: 'pinei001', 544150: 'suara001', 682868: 'ramob001', 500779: 'quinj001', 661388: 'contw002', 595453: 'wallc001', 682515: 'portl001', 663527: 'nevit001', 642546: 'hernj004', 694363: 'shusj001', 661309: 'marta006', 703492: 'moran001', 642201: 'white006', 592859: 'wilks001', 687606: 'schup002', 641482: 'cortn001', 501985: 'minom001', 656876: 'rasmd002', 669222: 'senzn001', 642721: 'gutik001', 688138: 'evanl001', 666214: 'wentj001', 687570: 'priec003', 664161: 'swarm001', 663743: 'fortn001', 694197: 'genaa001', 670912: 'oviej001', 656222: 'beekj001', 518735: 'grany001', 687922: 'lucae002', 624418: 'castr005', 543063: 'crawb001', 641531: 'dozih001', 621446: 'brinl001', 663368: 'perkb002', 592669: 'renfh001', 687792: 'herzd001', 681869: 'dubis001', 681546: 'outmj002', 689818: 'sandd005', 676050: 'naugp001', 518633: 'duffd001', 671056: 'herri001', 467055: 'sandp001', 680716: 'ornej001', 650911: 'sancc002', 605353: 'machv001', 669310: 'vanec001', 663878: 'pearn001', 656730: 'megit001', 605504: 'thomd004', 445213: 'kintb001', 806367: 'hillt003', 519203: 'rizza001', 624414: 'arroc001', 688760: 'crimb001', 669294: 'campp001', 665120: 'walsj001', 666310: 'naylb001', 453568: 'blacc001', 686681: 'massm001', 649557: 'diaza003', 676572: 'wagae001', 658069: 'fuenj001', 571745: 'hanim001', 703155: 'montl003', 666185: 'carld002', 702616: 'hollj003', 666703: 'rosae002', 686531: 'lipca001', 666969: 'garca005', 665833: 'cruzo001', 679631: 'vavrt001', 681911: 'vesia001', 544931: 'stras001', 602080: 'caste001', 650333: 'arral001', 680951: 'nikhd001', 516782: 'marts002', 676961: 'bousc001', 451594: 'fowld001', 658551: 'fernj006', 686642: 'ellaf001', 605507: 'thomz001', 656288: 'canng001', 663538: 'hoern001', 663795: 'hagej002', 693313: 'seymc001', 681035: 'scotc001', 808982: 'lee-j001', 663993: 'lowen001', 689981: 'ryanr003', 620443: 'torrl001', 661269: 'gutiv001', 694388: 'lopej008', 805672: 'pricc001', 800543: 'depaj005', 596451: 'quinr003', 624585: 'solej001', 605288: 'housa001', 683175: 'philc001', 694876: 'inglc001', 571521: 'brotr001', 687401: 'ortij005', 680737: 'helmm001', 641525: 'dixob001', 542303: 'ozunm001', 668901: 'vienm001', 621074: 'ruckm001', 643376: 'jansd001', 672012: 'blact003', 667297: 'nanct001', 592407: 'holab001', 553988: 'machd001', 622250: 'sborj002', 650619: 'vilom001', 606996: 'hartk002', 608597: 'guzmr001', 519326: 'strih001', 609280: 'andum001', 701350: 'anthr001', 668853: 'shena001', 677944: 'ceccs001', 808959: 'muram001', 607625: 'lugos001', 829272: 'ogass001', 676896: 'rollc001', 691783: 'lawlj001', 608841: 'menej001', 600858: 'arteh001', 641726: 'jeffd001', 605170: 'carav001', 686527: 'canzd001', 445055: 'jay-j001', 641561: 'fargj001', 681867: 'crisc002', 547179: 'lorem002', 823550: 'songs001', 664770: 'luken001', 666783: 'diazy003', 575929: 'contw001', 695243: 'millm004', 471911: 'carrc003', 686759: 'hopkt001', 693409: 'priec002', 695020: 'murrt001', 665152: 'kremd001', 676632: 'madrb002', 677942: 'alexb001', 543543: 'millb002', 621237: 'alvaj004', 672701: 'devej001', 681217: 'silsc001', 623381: 'pannt001', 621345: 'minta001', 670241: 'vined001', 641154: 'lopep002', 657097: 'webbj002', 592178: 'bryak001', 663911: 'plumn001', 621097: 'waguj001', 641793: 'littz001', 666801: 'castr006', 672016: 'clard004', 543309: 'higak001', 666135: 'kiria001', 663465: 'allak001', 670950: 'richt001', 605119: 'andeb006', 669373: 'skubt001', 543101: 'desca001', 686217: 'frels001', 680718: 'barga001', 686753: 'jamed003', 641511: 'delaj004', 675911: 'stris002', 680700: 'palar002', 691728: 'veenz001', 547001: 'potec001', 694377: 'yorkn001', 605538: 'wislm001', 607188: 'farij001', 666160: 'monim001', 645277: 'albio001', 621052: 'reyea004', 666152: 'hamid002', 695720: 'whitt003', 694728: 'mattb001', 642162: 'valap001', 663776: 'sandp002', 694918: 'tidwb001', 669257: 'smitw003', 605488: 'sprij001', 672284: 'kelej001', 405395: 'pujoa001', 518489: 'brasr001', 628451: 'ibana001', 570256: 'polag001', 661531: 'servb001', 615698: 'quanc001', 682848: 'rodre006', 686780: 'pagep001', 624503: 'gordn001', 664774: 'wadel001', 667376: 'sancm001', 542364: 'orter001', 657031: 'taylj001', 675627: 'grovm001', 657557: 'dejop001', 687830: 'gipss001', 663967: 'salac001', 665742: 'sotoj001', 605137: 'bellj005', 571666: 'fierm001', 608344: 'irvic001', 608070: 'ramij003', 666171: 'zefer001', 666906: 'alu-j001', 666721: 'castm003', 672456: 'montk001', 670768: 'gonzl005', 703197: 'arrom001', 628345: 'nuned002', 624413: 'alonp001', 642451: 'libel001', 656582: 'joe-c001', 605135: 'bassc001', 450203: 'mortc002', 656248: 'boucs001', 642133: 'tellr001', 608650: 'ennsd001', 621493: 'wardt002', 622663: 'sevel001', 687273: 'mathq001', 676551: 'hickb003', 656578: 'jacka003', 600474: 'sevep001', 571901: 'loupa001', 691858: 'sernj001', 641656: 'hamii001', 680744: 'maddt001', 669134: 'campl002', 657093: 'watks003', 663554: 'mizec001', 572020: 'paxtj001', 678906: 'tengk001', 542194: 'bethc001', 684320: 'rodry003', 670462: 'owenh003', 663796: 'montc002', 676083: 'junkj001', 621114: 'burrr002', 544725: 'garcl004', 641672: 'hatct001', 686611: 'crewd001', 425844: 'greiz001', 679529: 'torks001', 608324: 'brega001', 676206: 'tarnf001', 621532: 'bemba001', 605156: 'brooa001', 602104: 'uriar001', 683083: 'nunen001', 676714: 'hughb002', 596825: 'garcr005', 668885: 'marta007', 453265: 'watst001', 694410: 'grool001', 694477: 'patrc001', 695505: 'burnc003', 666182: 'bichb001', 656695: 'matij001', 615699: 'robsj001', 676092: 'snidc001', 547172: 'woltt001', 669899: 'wardr001', 595751: 'alfaj002', 673995: 'wendd001', 673490: 'kim-h002', 573131: 'ruf-d001', 665923: 'ruize001', 677588: 'tenaj001', 543105: 'dicka001', 701649: 'triaj001', 660821: 'sancj003', 666179: 'beers001', 699302: 'rodrh004', 623167: 'flexc001', 686993: 'sterj001', 431148: 'kazms001', 542992: 'burna003', 608334: 'fulmc001', 572125: 'selms001', 687478: 'devac002', 640455: 'manas001', 669743: 'calla002', 665019: 'clemk001', 645801: 'fordm002', 642336: 'mejif001', 689414: 'hickl001', 606965: 'devec001', 691373: 'garcj008', 641779: 'leblc001', 605412: 'panij002', 455139: 'chirr001', 692230: 'rodrc003', 572039: 'piscs001', 687363: 'scotv001', 660623: 'ynoah001', 670970: 'morea001', 673929: 'leasj001', 571863: 'kochm001', 683232: 'mearn001', 663531: 'allel002', 700249: 'povic001', 682847: 'ortil003', 656427: 'flahj002', 527038: 'florw001', 656986: 'sousb001', 518586: 'culbc001', 699151: 'paezj001', 675848: 'mejij003', 665066: 'paynt001', 676694: 'meyej002', 811965: 'kuroj001', 660829: 'parkh001', 543829: 'gordd002', 682988: 'lockt001', 660766: 'yepej001', 805373: 'alvan001', 672761: 'perew002', 670351: 'rojaj002', 669722: 'davil002', 518902: 'kozmp001', 672580: 'garcm003', 801139: 'tollp001', 649144: 'wella001', 642547: 'peraf001', 806068: 'emerc001', 702021: 'dionw001', 665621: 'garcr007', 670329: 'garcr006', 695418: 'lordb001', 810938: 'willb004', 663773: 'hoeib001', 669212: 'morge001', 668472: 'pratn001', 457763: 'poseb001', 682657: 'marta008', 682626: 'alvaf001', 686752: 'pepir001', 676879: 'ashba003', 663567: 'lambp001', 605483: 'snelb001', 608369: 'seagc001', 607560: 'harpr001', 656883: 'reetj001', 804267: 'thorz001', 691907: 'chent001', 702222: 'crawj003', 624512: 'mcgur002', 542914: 'bassa001', 666128: 'felim002', 662139: 'varsd001', 806960: 'moral001', 669060: 'wilsb003', 642770: 'guerj004', 689147: 'kerko001', 685107: 'venea001', 664141: 'brubj001', 670102: 'franb002', 669720: 'haysa001', 681343: 'smits003', 666164: 'ruthb001', 644374: 'chany001', 453268: 'bardd001', 641933: 'oneit001', 592885: 'yelic001', 542454: 'santd001', 699013: 'valde003', 687799: 'marlc001', 591971: 'valeb001', 669309: 'perej003', 645444: 'herrj003', 681432: 'littl001', 672282: 'detmr001', 664126: 'fairp001', 802419: 'harrt002', 592314: 'foltm001', 678218: 'valeb002', 650489: 'castw003', 690829: 'joycb001', 666163: 'rortb001', 669199: 'bachl001', 643256: 'cimba001', 621366: 'borur001', 621107: 'efliz001', 503556: 'gonzm002', 684442: 'drakk001', 543257: 'grosr001', 596057: 'norrd002', 663485: 'sandc001', 656811: 'ohear001', 668665: 'nogos001', 607644: 'meanj001', 641487: 'crawj002', 572863: 'garnd001', 607208: 'turnt001', 683090: 'lugom001', 600524: 'nuner001', 661440: 'llovm001', 669020: 'rolir001', 663372: 'feltr001', 678545: 'basao001', 680474: 'schum002', 628711: 'uriaj001', 664299: 'javic001', 623508: 'giamt001', 608665: 'gravk001', 572233: 'walkc002', 700712: 'urenw001', 669308: 'reyns002', 657077: 'verda001', 573009: 'mantj002', 679156: 'pennw002', 669008: 'dawsr001', 642215: 'wilsw002', 669724: 'hanib001', 543482: 'maggd001', 608717: 'strac001', 677592: 'peree005', 677952: 'ashcb001', 669717: 'wilsw003', 664731: 'higgp001', 543685: 'renda001', 621006: 'martr006', 681909: 'deanj001', 668390: 'winnc001', 571448: 'arenn001', 676710: 'crawk001', 593974: 'peraw002', 595465: 'winkd001', 686973: 'varll001', 656546: 'hoffj003', 669358: 'baz-s001', 624133: 'suarr001', 435559: 'suzuk001', 607231: 'gantj002', 664058: 'fletd002', 642216: 'winaa001', 701519: 'adamt002', 675961: 'willa005', 641401: 'brogc001', 545121: 'vargi001', 803011: 'antos001', 688642: 'agnoz001', 643418: 'longs001', 608596: 'murpt002', 663611: 'madrn001', 658431: 'media001', 668663: 'barrt004', 656669: 'luplj001', 614173: 'cordf003', 663898: 'rodgb002', 606988: 'greig001', 669016: 'marsb002', 664123: 'effrs001', 660710: 'durar002', 681297: 'cowsc001', 595375: 'riddj001', 609275: 'mondr003', 680869: 'geloz001', 605347: 'lopej004', 669145: 'zimmb002', 681393: 'norbc001', 663478: 'davib006', 656557: 'houct001', 679881: 'martj012', 429722: 'sante001', 806146: 'lombg002', 682634: 'alcak001', 687798: 'roben002', 696270: 'johnr010', 678489: 'barrj004', 592518: 'machm001', 691951: 'aldes001', 607249: 'krizj001', 676782: 'mcdom002', 669200: 'mccom002', 573262: 'yastm001', 670046: 'rosek001', 691781: 'housb001', 664850: 'mazep001', 669384: 'delgr002', 660634: 'herny003', 699393: 'ramip001', 650402: 'torrg001', 503449: 'peraw001', 543939: 'wongk001', 592662: 'ray-r002', 695681: 'moorc002', 594835: 'gonzm005', 660761: 'suarj001', 669369: 'johnb005', 678894: 'pegul001', 657053: 'toust001', 592716: 'sampa001', 699115: 'jorgc001', 640470: 'alzoa001', 669387: 'mlodc001', 676609: 'cabaj001', 676439: 'feduh001', 678554: 'meadc001', 691277: 'delod001', 670242: 'wallm001', 663752: 'morrc001', 622446: 'rodrj005', 640457: 'meada001', 622666: 'camaj001', 683766: 'kossc001', 623515: 'jackd004', 670955: 'ucete001', 663423: 'thort002', 459964: 'joycm001', 592200: 'casac001', 681151: 'murrj001', 680574: 'mclam001', 669923: 'kirbg001', 701852: 'cavad001', 607200: 'fedde001', 675912: 'lowtz001', 675659: 'joneg003', 668968: 'crouh001', 676900: 'doror001', 804668: 'florr004', 541645: 'garca003', 657376: 'schmc002', 519141: 'pomed001', 802415: 'simpc001', 621439: 'buxtb001', 641835: 'mayzt001', 669364: 'edwax001', 671277: 'garcl006', 668751: 'mitcc002', 453281: 'leblw001', 621573: 'deana001', 678662: 'tovae001', 542208: 'perec003', 656353: 'davit005', 656495: 'guthd001', 523260: 'kellj001', 805367: 'meidc001', 621121: 'mccul002', 701762: 'kurtn001', 664068: 'kings001', 674072: 'henrt001', 657129: 'wilsm003', 519058: 'mousm001', 667428: 'kochg001', 656232: 'bielb001', 527054: 'tehej001', 621500: 'mathw001', 806188: 'gibsc001', 680779: 'davih001', 519076: 'nelsj004', 683004: 'leitj001', 640902: 'perej004', 642082: 'siscc001', 675540: 'currx001', 663969: 'philt002', 671289: 'freet001', 664353: 'urquj001', 694297: 'pfaab001', 623205: 'velaa001', 670869: 'sotol001', 643269: 'craiw001', 691016: 'sodet001', 630105: 'cronj001', 808825: 'seara001', 579328: 'kikuy001', 572971: 'keucd001', 643615: 'zeuct001', 641360: 'bickp001', 624522: 'thomk002', 608652: 'farrl001', 434378: 'verlj001', 592743: 'simma001', 703607: 'bolth001', 678368: 'bellv001', 686610: 'waldk003', 681190: 'vasqr001', 571718: 'goodb001', 664350: 'sancs001', 693304: 'gonzn001', 676467: 'gordc001', 660546: 'diazy002', 623465: 'phile001', 623993: 'santa003', 805999: 'ewina001', 642211: 'willj006', 608422: 'godoj001', 696146: 'smith001', 702674: 'danac001', 676882: 'seagc002', 676113: 'deloz001', 677595: 'maurr002', 702281: 'snelr001', 642350: 'sirij001', 641513: 'demet001', 657140: 'wrigk001', 679775: 'backk001', 676566: 'rosss001', 676775: 'winnk001', 701678: 'lee-h001', 670764: 'wallt003', 656467: 'gittc001', 664285: 'valdf001', 682818: 'pinay001', 642137: 'thomc003', 682254: 'montm003', 671976: 'petet002', 571616: 'dermm001', 805673: 'mattz001', 624419: 'ciufn001', 656775: 'mullc002', 621261: 'oswac001', 690993: 'keitc001', 457918: 'happj001', 805805: 'jenkw001', 605182: 'clevm001', 695508: 'caulc001', 671131: 'rutlj002', 687221: 'rushd001', 663799: 'terrc001', 663738: 'lyncd001', 703520: 'bateb002', 543518: 'mcgos001', 695534: 'pettc002', 694376: 'whits003', 608577: 'mazan001', 519043: 'moorm003', 607680: 'pillk001', 656509: 'harrm003', 660271: 'ohtas001', 666922: 'aguir002', 669127: 'langs001', 700652: 'pipek001', 676130: 'buttj001', 807727: 'mcadc001', 607111: 'wilsj005', 687924: 'aguij002', 592254: 'delej003', 489119: 'milew001', 607968: 'rucid001', 664849: 'yound005', 691620: 'querj002', 672578: 'hernc006', 621112: 'blacp001', 672279: 'sianm001', 570560: 'sancc001', 808975: 'kim-h003', 641583: 'fowld002', 606115: 'arcio002', 694249: 'carrc006', 592656: 'ramoh001', 606213: 'mercy001', 683002: 'hendg002', 571479: 'bella001', 641555: 'escaj001', 657757: 'sheeg001', 678577: 'perej005', 693855: 'seymi001', 571875: 'lambj001', 664196: 'andet003', 679822: 'foscj001', 641778: 'lauee001', 664714: 'newsl001', 518595: 'darnt001', 656941: 'schwk001', 641941: 'pagae001', 669330: 'wellt003', 693433: 'woo-b001', 596056: 'nogoj001', 519222: 'romia002', 640444: 'croww001', 605253: 'goret001', 664057: 'steva001', 682990: 'prieq001', 593334: 'germd001', 690990: 'hortc001', 686730: 'spiec001', 676272: 'millb005', 677941: 'adamj003', 702176: 'rodea001', 502624: 'andec001', 675915: 'banud001', 650331: 'diazl001', 518692: 'freef001', 543766: 'shawb001', 691026: 'winnm001', 650907: 'pintr003', 461865: 'romia001', 678692: 'henrr001', 656793: 'nelsn001', 624513: 'nuned001', 684007: 'imans001', 665804: 'amaym001', 687859: 'johnt003', 643217: 'benia002', 641682: 'hendr003', 669234: 'mallj001', 641871: 'middk001', 596049: 'moris001', 696131: 'blacm001', 683011: 'volpa001', 607455: 'banda001', 689041: 'thomr008', 694973: 'skenp001', 663704: 'mcarj001', 506703: 'sanca007', 656627: 'kolom001', 671111: 'peras001', 664062: 'gonst001', 622694: 'herne002', 520471: 'galvf001', 663623: 'irvij001', 592644: 'pluta001', 668723: 'vilar001', 668752: 'ellid003', 689441: 'crowc001', 552640: 'kitta001', 669256: 'solan001', 605151: 'brada001', 572191: 'taylm002', 607481: 'bumma001', 547004: 'ruizr002', 667755: 'sorij002', 622761: 'matej003', 553902: 'astuw001', 691176: 'domij003', 545358: 'stasm001', 596117: 'stubg001', 665926: 'gimea001', 607536: 'freek001', 667463: 'kingj002', 675921: 'howas003', 594902: 'liveb001', 668930: 'turab002', 666201: 'manoa001', 657136: 'wongc001', 657709: 'papim001', 681066: 'bushk001', 643493: 'pruia001', 677800: 'abrew002', 805074: 'marty002', 694813: 'stong001', 543877: 'vazqc001', 675649: 'millb003', 683953: 'bazzt001', 650828: 'sante002', 502273: 'freem002', 669699: 'shewb001', 656420: 'feyej001', 665953: 'chapa002', 592419: 'hoyij001', 672391: 'ort-k001', 669707: 'trioj001', 541640: 'ramie004', 664789: 'tom-k001', 837227: 'imait001', 668904: 'lewir003', 682985: 'greer003', 685116: 'kitca001', 687231: 'hernd006', 691594: 'sanoj001', 641929: 'odomj001', 702352: 'bives001', 676701: 'treja001', 518886: 'kimbc001', 669360: 'cruzt003', 598264: 'barnm001', 683748: 'mesav001', 666374: 'brasm001', 672642: 'berrs002', 688107: 'gassr001', 666126: 'cortc001', 593934: 'sanom001', 696285: 'younj004', 519317: 'stanm004', 664314: 'flore001', 656371: 'diazi001', 663604: 'lockb001', 656731: 'megit002', 644433: 'tromc001', 674003: 'bradc003', 624641: 'sosae001', 642456: 'barrl001', 668948: 'mccak003', 578428: 'iglej001', 656403: 'ellid002', 656252: 'bradb002', 700241: 'mcgrm001', 802408: 'mautb001', 666139: 'lowej002', 547379: 'perer003', 680837: 'fitzr001', 656212: 'barnc002', 656322: 'coons001', 700250: 'riceb001', 642232: 'yarbr001', 672356: 'ariag002', 641786: 'lewik001', 621368: 'heart001', 681624: 'pagea001', 542255: 'incie001', 656641: 'latzj001', 641313: 'andet001', 701358: 'smitc010', 689254: 'fluhm001', 682175: 'jacqj001', 624424: 'confm001', 457803: 'brucj001', 671732: 'butll001', 695731: 'montb002', 425877: 'moliy001', 687749: 'bowej001', 650559: 'delab001', 624415: 'biggc002', 696030: 'osuna003', 650968: 'pozoy001', 665795: 'cabre003', 666624: 'morec001', 664011: 'ambut001', 677651: 'garcl007', 596748: 'franm004', 592767: 'smyld001', 622786: 'tinoj001', 656818: 'overc001', 667452: 'julkc001', 665922: 'muzzs001', 660758: 'fabis001', 686555: 'colli001', 676606: 'margn001', 542947: 'bleir001', 680573: 'woods002', 672724: 'perao002', 621466: 'stewd002', 660707: 'monte001', 693307: 'dingd001', 668832: 'mccak004', 687394: 'branj003', 594838: 'gossp001', 814490: 'pecke001', 605138: 'benjw001', 543510: 'mccaj001', 605276: 'hessd001', 643778: 'webbt001', 681857: 'olsor001', 489446: 'yatek001', 647315: 'pop-z001'}
parks92={2395: 'SFO03', 3289: 'NYC20', 32: 'MIL06', 17: 'CHI11', 2: 'BAL12', 2602: 'CIN09', 2392: 'HOU03', 2680: 'SAN02', 2889: 'STL10', 2681: 'PHI13', 22: 'LOS03', 680: 'SEA03', 14: 'TOR02', 4169: 'MIA02', 4705: 'ATL03', 7: 'KAN06', 15: 'PHO01', 4: 'CHI12', 3309: 'WAS11', 2394: 'DET05', 3313: 'NYC21', 3: 'BOS07', 5325: 'ARL03', 5: 'CLE08', 3312: 'MIN04', 19: 'DEN02', 31: 'PIT08', 1: 'ANA01', 2529: 'SAC01', 12: 'STP01', 5340: 'MEX02', 5355: 'LAS02', 5445: 'DYE01', 2735: 'WIL02'}
normal92={'2021ANA': 'ANA01', '2021CHN': 'CHI11', '2021CIN': 'CIN09', '2021COL': 'DEN02', '2021DET': 'DET05', '2021KCA': 'KAN06', '2021MIA': 'MIA02', '2021MIL': 'MIL06', '2021NYA': 'NYC21', '2021ATH': 'OAK01', '2021PHI': 'PHI13', '2021SDN': 'SAN02', '2021SEA': 'SEA03', '2021BOS': 'BOS07', '2021CLE': 'CLE08', '2021TEX': 'ARL03', '2021WAS': 'WAS11', '2021BAL': 'BAL12', '2021CHA': 'CHI12', '2021HOU': 'HOU03', '2021MIN': 'MIN04', '2021NYN': 'NYC20', '2021PIT': 'PIT08', '2021SLN': 'STL10', '2021TOR': 'TOR02', '2021ARI': 'PHO01', '2021ATL': 'ATL03', '2021LAN': 'LOS03', '2021SFN': 'SFO03', '2021TBA': 'STP01', '2021OAK': 'OAK01', '2022ANA': 'ANA01', '2022ARI': 'PHO01', '2022ATL': 'ATL03', '2022CHN': 'CHI11', '2022KCA': 'KAN06', '2022SLN': 'STL10', '2022WAS': 'WAS11', '2022COL': 'DEN02', '2022DET': 'DET05', '2022MIN': 'MIN04', '2022NYA': 'NYC21', '2022PHI': 'PHI13', '2022SFN': 'SFO03', '2022TBA': 'STP01', '2022TOR': 'TOR02', '2022BAL': 'BAL12', '2022TEX': 'ARL03', '2022CHA': 'CHI12', '2022CIN': 'CIN09', '2022PIT': 'PIT08', '2022LAN': 'LOS03', '2022MIA': 'MIA02', '2022MIL': 'MIL06', '2022SDN': 'SAN02', '2022BOS': 'BOS07', '2022CLE': 'CLE08', '2022NYN': 'NYC20', '2022SEA': 'SEA03', '2022HOU': 'HOU03', '2022ATH': 'OAK01', '2022OAK': 'OAK01', '2023BOS': 'BOS07', '2023CHN': 'CHI11', '2023CIN': 'CIN09', '2023HOU': 'HOU03', '2023KCA': 'KAN06', '2023LAN': 'LOS03', '2023MIA': 'MIA02', '2023NYA': 'NYC21', '2023ATH': 'OAK01', '2023SDN': 'SAN02', '2023SEA': 'SEA03', '2023SLN': 'STL10', '2023TBA': 'STP01', '2023TEX': 'ARL03', '2023WAS': 'WAS11', '2023CHA': 'CHI12', '2023MIL': 'MIL06', '2023ARI': 'PHO01', '2023ATL': 'ATL03', '2023COL': 'DEN02', '2023DET': 'DET05', '2023ANA': 'ANA01', '2023BAL': 'BAL12', '2023CLE': 'CLE08', '2023MIN': 'MIN04', '2023NYN': 'NYC20', '2023PHI': 'PHI13', '2023PIT': 'PIT08', '2023SFN': 'SFO03', '2023TOR': 'TOR02', '2024SDN': 'SAN02', '2024LAN': 'LOS03', '2024ARI': 'PHO01', '2024BAL': 'BAL12', '2024CHA': 'CHI12', '2024CIN': 'CIN09', '2024HOU': 'HOU03', '2024KCA': 'KAN06', '2024MIA': 'MIA02', '2024ATH': 'OAK01', '2024SEA': 'SEA03', '2024TBA': 'STP01', '2024TEX': 'ARL03', '2024NYN': 'NYC20', '2024PHI': 'PHI13', '2024CHN': 'CHI11', '2024WAS': 'WAS11', '2024MIL': 'MIL06', '2024MIN': 'MIN04', '2024SLN': 'STL10', '2024ANA': 'ANA01', '2024ATL': 'ATL03', '2024COL': 'DEN02', '2024DET': 'DET05', '2024NYA': 'NYC21', '2024PIT': 'PIT08', '2024SFN': 'SFO03', '2024CLE': 'CLE08', '2024TOR': 'TOR02', '2024BOS': 'BOS07', '2024OAK': 'OAK01', '2025CHN': 'CHI11', '2025ARI': 'PHO01', '2025CHA': 'CHI12', '2025CIN': 'CIN09', '2025HOU': 'HOU03', '2025KCA': 'KAN06', '2025LAN': 'LOS03', '2025MIA': 'MIA02', '2025NYA': 'NYC21', '2025SDN': 'SAN02', '2025SEA': 'SEA03', '2025SLN': 'STL10', '2025TEX': 'ARL03', '2025TOR': 'TOR02', '2025WAS': 'WAS11', '2025TBA': 'TAM02', '2025ATH': 'SAC01', '2025BAL': 'BAL12', '2025MIL': 'MIL06', '2025PHI': 'PHI13', '2025MIN': 'MIN04', '2025ANA': 'ANA01', '2025ATL': 'ATL03', '2025BOS': 'BOS07', '2025COL': 'DEN02', '2025DET': 'DET05', '2025NYN': 'NYC20', '2025PIT': 'PIT08', '2025SFN': 'SFO03', '2025CLE': 'CLE08', '2026SFN': 'SFO03', '2026BAL': 'BAL12', '2026CHN': 'CHI11', '2026CIN': 'CIN09', '2026HOU': 'HOU03', '2026LAN': 'LOS03', '2026MIL': 'MIL06', '2026NYN': 'NYC20', '2026PHI': 'PHI13', '2026SDN': 'SAN02', '2026SEA': 'SEA03', '2026SLN': 'STL10', '2026ATL': 'ATL03', '2026MIA': 'MIA02', '2026TOR': 'TOR02', '2026ARI': 'PHO01', '2026KCA': 'KAN06', '2026ANA': 'ANA01', '2026ATH': 'SAC01', '2026BOS': 'BOS07', '2026CHA': 'CHI12', '2026CLE': 'CLE08', '2026COL': 'DEN02', '2026DET': 'DET05', '2026MIN': 'MIN04', '2026NYA': 'NYC21', '2026PIT': 'PIT08', '2026TEX': 'ARL03', '2026WAS': 'WAS11', '2026TBA': 'STP01'}
exception92={'TOR202104080': 'DUN01', 'TOR202104090': 'DUN01', 'TOR202104100': 'DUN01', 'TOR202104120': 'DUN01', 'TOR202104130': 'DUN01', 'TOR202104140': 'DUN01', 'TOR202104270': 'DUN01', 'TOR202104280': 'DUN01', 'TOR202104300': 'DUN01', 'TOR202105010': 'DUN01', 'TOR202105020': 'DUN01', 'TOR202105140': 'DUN01', 'TOR202105150': 'DUN01', 'TOR202105160': 'DUN01', 'TOR202105180': 'DUN01', 'TOR202105190': 'DUN01', 'TOR202105200': 'DUN01', 'TOR202105210': 'DUN01', 'TOR202105220': 'DUN01', 'TOR202105230': 'DUN01', 'TOR202105240': 'DUN01', 'TOR202106010': 'BUF05', 'TOR202106020': 'BUF05', 'TOR202106040': 'BUF05', 'TOR202106050': 'BUF05', 'TOR202106060': 'BUF05', 'TOR202106150': 'BUF05', 'TOR202106160': 'BUF05', 'TOR202106170': 'BUF05', 'TOR202106240': 'BUF05', 'TOR202106250': 'BUF05', 'TOR202106260': 'BUF05', 'TOR202106270': 'BUF05', 'TOR202106290': 'BUF05', 'TOR202106300': 'BUF05', 'TOR202107010': 'BUF05', 'TOR202107020': 'BUF05', 'TOR202107030': 'BUF05', 'TOR202107040': 'BUF05', 'TOR202107160': 'BUF05', 'TOR202107181': 'BUF05', 'TOR202107182': 'BUF05', 'TOR202107190': 'BUF05', 'TOR202107210': 'BUF05', 'CHA202108120': 'DYE01', 'CLE202108220': 'WIL02', 'CIN202208110': 'DYE01', 'BAL202208210': 'WIL02', 'SDN202304290': 'MEX02', 'SDN202304300': 'MEX02', 'SLN202306240': 'LON01', 'SLN202306250': 'LON01', 'WAS202308200': 'WIL02', 'SDN202403200': 'SEO01', 'LAN202403210': 'SEO01', 'COL202404270': 'MEX02', 'COL202404280': 'MEX02', 'NYN202406080': 'LON01', 'PHI202406090': 'LON01', 'SLN202406200': 'BIR01', 'DET202408180': 'WIL02', 'CHN202503180': 'TOK01', 'CHN202503190': 'TOK01', 'CIN202508020': 'BST01', 'NYN202508170': 'WIL02', 'ARI202604250': 'MEX02', 'ARI202604260': 'MEX02', 'ATH202606080': 'LAS02', 'ATH202606090': 'LAS02', 'ATH202606100': 'LAS02', 'ATH202606120': 'LAS02', 'ATH202606130': 'LAS02', 'ATH202606140': 'LAS02', 'MIN202608130': 'DYE01', 'MIL202608230': 'WIL02', 'BOS202609270': 'STP01'}

clubs92=dict(zip([108,109,110,111,112,113,114,115,116,117,118,119,120,121,133,134,135,136,137,138,139,140,141,142,143,144,145,146,147,158],"ANA ARI BAL BOS CHN CIN CLE COL DET HOU KCA LAN WAS NYN ATH PIT SDN SEA SFN SLN TBA TEX TOR MIN PHI ATL CHA MIA NYA MIL".split()))
limits92=[('Hits',1,0),('Hits',2,0),('Total bases',2,1),('Home runs',1,2),('Runs',1,3),('RBI',1,4),('Walks',1,5),('Batter strikeouts',1,6),('Pitcher strikeouts',4,0),('Pitcher strikeouts',6,0),('Outs',15,1),('Earned runs',3,2)]
def club92(t):return 'ATH' if t=='OAK' else t.split()[0]
def state92():
 return collections.defaultdict(float),collections.defaultdict(list),collections.defaultdict(list),collections.defaultdict(list),collections.defaultdict(list)
def reset92(state):
 for t in state[0]:state[0][t]*=.65
def lines92(db,i):
 result=[{},{}]
 for s,p,n,raw in db.execute('select side,player_id,name,stats from player_stats where game=?',(i,)):
  z=json.loads(raw)
  def v(*keys):return [int(z.get(k,0)) for k in keys]
  h,b,t,hr,r,rbi,w,k,pa=v('B_H','B_D','B_T','B_HR','B_R','B_RBI','B_W','B_K','B_PA')
  batter=[h,h+b+2*t+3*hr,hr,r,rbi,w,k,pa] if pa else []
  pitcher=v('P_K','P_IPOUTS','P_ER','P_H','P_W','P_BFP') if z.get('P_GS')=='1' else []
  if batter or pitcher:result[int(s=='A')][p]=[n,batter,pitcher]
 return result
def starter92(a):return next((p for p,z in a.items() if z[2]),None)
def update92(st,d,h,o,x,y,park,boxes):
 elo,teams,parks,bat,pit=st
 delta=12*(int(x>y)-sigmoid((elo[h]-elo[o]+24)*math.log(10)/400))
 parks[park].append(x+y-9)
 for j,(t,u,f,g) in enumerate([(h,o,x,y),(o,h,y,x)]):
  hitters={};relief=0
  for p,(name,b,z) in boxes[j].items():
   if b:bat[p].append((d,b));hitters[p]=name
   if z:pit[p].append((d,z));relief=max(0,27-z[1])
  sums=[sum(r[1][k] for r in boxes[j].values() if r[1]) for k in (0,1,5,6)]
  teams[t].append([d,f-g,f+g-9,elo[u]/100,relief,*sums,hitters])
 elo[h]+=delta;elo[o]-=delta
def avg92(a,n,k):return sum(r[k] for r in a[-n:])/max(1,min(n,len(a)))
def context92(st,d,h,o,park,sp):
 elo,teams,parks,bat,pit=st
 def team(t):
  a=teams[t][-40:]
  return [elo[t]/100,min(4,d-a[-1][0]) if a else 4,sum(r[4] for r in a if d-r[0]<=3)]+[avg92(a,n,k) for n in (10,40) for k in (1,2,3,5,6,7,8)]
 def arm(p):
  rec=pit.get(p,[])[-18:];z=[r[1] for r in rec]
  return [len(z),min(10,d-rec[-1][0]) if rec else 0]+[avg92(z,n,k) for n in (4,18) for k in range(6)]
 u,v=team(h),team(o);a,b=map(arm,sp);r=parks[park][-160:]
 def pair(x,y):return [m-n for m,n in zip(x,y)]+[m+n for m,n in zip(x,y)]
 return pair(u,v)+[sum(r)/(len(r)+40)],pair(a,b),[u,v],[a,b]
def features92(st,d,h,o,sp,context):
 _,teams,_,bat,pit=st
 base,_,off,arms=context
 for j,t in enumerate([h,o]):
  recent={p:name for r in teams[t][-6:] for p,name in r[-1].items()}
  for p,name in recent.items():
   rows=[z for dt,z in bat[p][-35:] if d-dt<365]
   if len(rows)<8 or avg92(rows,5,7)<2:continue
   common=[j,base[-1],len(rows),avg92(rows,5,7),avg92(rows,35,7),avg92(rows,35,1),avg92(rows,35,6),*off[1-j][:5]]
   yield j,p,name,False,rows,common,arms[1-j]
  p=sp[j]
  if p:
   rows=[z for dt,z in pit.get(p,[])[-18:] if d-dt<480]
   if len(rows)>=4:yield j,p,'',True,rows,[j,base[-1],*arms[j],*off[1-j]],None
def target92(rows,k):
 _,t,index=limits92[k];v=[r[index] for r in rows];a=sum(v)/len(v);n=sum(u>=t for u in v)
 return [(n+1)/(len(v)+2),math.log((n+.5)/(len(v)-n+.5)),a,sum(v[-5:])/min(5,len(v)),a*a]
def dot92(model,x,base,linear=False):
 w=model[0]
 if not w:return base
 if len(x)+1!=len(w):raise ValueError('Unexpected baseball features')
 v=w[0]+sum(a*b for a,b in zip(w[1:],x))
 return v if linear else sigmoid(v)
def key92(n):
 return keys92.get(int(n),'mlb:'+str(n))
def clubsFor92(g):
 return [clubs92[g['teams'][s]['team']['id']] for s in ('home','away')]
def site92(g):return parks92.get(g['venue']['id'],'v'+str(g['venue']['id']))
def lineup92(g):
 b=data85('https://statsapi.mlb.com/api/v1/game/'+str(int(g['gamePk']))+'/boxscore')['teams']
 sides=[b[k] for k in ('home','away')]
 if [t['team']['id'] for t in sides]!=[g['teams'][k]['team']['id'] for k in ('home','away')]:raise ValueError('Team mismatch')
 return sides
def final92(g):
 boxes=[]
 sides=lineup92(g)
 for t in sides:
  players={}
  for item in t['players'].values():
   person=item['person'];b=item['stats']['batting'];p=item['stats']['pitching']
   bat=[int(b[k]) for k in ('hits','totalBases','homeRuns','runs','rbi','baseOnBalls','strikeOuts','plateAppearances')] if b.get('plateAppearances') else []
   arm=[int(p[k]) for k in ('strikeOuts','outs','earnedRuns','hits','baseOnBalls','battersFaced')] if p.get('gamesStarted') else []
   if bat or arm or b.get('runs'):players[key92(person['id'])]=[person['fullName'],bat,arm]
  if sum(bool(r[1]) for r in players.values())<8 or not starter92(players):raise ValueError('Incomplete baseball report')
  boxes.append(players)
 scores=[int(g['teams'][s]['score']) for s in ('home','away')]
 if any(sum(int(z['stats']['batting'].get('runs',0)) for z in t['players'].values())!=v for t,v in zip(sides,scores)):raise ValueError('Runs do not reconcile')
 return [*clubsFor92(g),*scores,site92(g),boxes]
def project92(st,g,orders):
 h,o=clubsFor92(g);d=datetime.date.fromisoformat(g['officialDate']).toordinal()
 listed=[g['teams'][s].get('probablePitcher') or {} for s in ('home','away')]
 sp=[key92(z['id']) if z.get('id') else None for z in listed]
 ctx=context92(st,d,h,o,site92(g),sp);x,arms=ctx[:2]
 full=all(sp);team=[]
 for k,b in enumerate([sigmoid((100*x[0]+24)*math.log(10)/400),x[0]+.25,9+x[21]/2]):
  team.append(dot92(models92[k][int(full)],x+arms if full else x,b,k!=0))
 records=[]
 for j,p,name,pitch,rows,common,arm in features92(st,d,h,o,sp,ctx):
  if not pitch and orders[j] and p not in orders[j]:continue
  if pitch:name=listed[j].get('fullName',p)
  rates=[];prior={}
  for k in (range(8,12) if pitch else range(8)):
   label,limit,index=limits92[k];z=target92(rows,k)
   include=not pitch and bool(sp[1-j])
   v=dot92(models92[k+3][int(include)],common+z+(arm if include else []),z[0])
   prior[label]=min(v,prior.get(label,1));rates.append([k,prior[label]])
  records.append([j,p,name,pitch,len(rows),rates]);unify103(108,records[-1])
 weather=g.get('weather') or {}
 return dict(team=team,players=records,starters=[z.get('fullName','Unconfirmed') for z in listed],full=full,lineups=[bool(z) for z in orders],park=g['venue'].get('name','Unknown park'),weather=' · '.join(str(weather[k]) for k in ('condition','temp','wind') if weather.get(k)),number=g.get('gameNumber',1),bull=[ctx[2][j][2] for j in range(2)])
def grade92(c):
 for uid,raw,final in list(c.execute('select f.uid,f.raw,m.body from forecasts89 f join mlb92 m using(uid) where f.league=108 and f.result is null')):
  h,o,x,y,park,boxes=json.loads(final);r=json.loads(raw);p,m,t=r['team']
  errors=collections.defaultdict(list);missing=0
  for j,pid,_,pitch,n,rates in r['players']:
   v=boxes[j].get(pid,[None,[],[]])[1+int(pitch)]
   if not v:missing+=1;continue
   for k,q in rates:
    label,limit,index=limits92[k];errors[str(k)].append((q-int(v[index]>=limit))**2)
  score=[int((p>=.5)==(x>y)),(p-int(x>y))**2,abs(m-x+y),abs(t-x-y),errors,missing,r['full']]
  with c:c.execute('update forecasts89 set result=? where uid=? and league=108 and result is null',(json.dumps(score),uid))
def history92(db,c,day):
 st=state92();season=None
 for s,date,i,h,o,x,y,src in db.execute("select season,day,id,home,away,h,a,source from games where league=108 and day<? and day<'2027-01-01' order by day,id",(str(day),)):
  if s!=season:reset92(st);season=s
  h,o=club92(h),club92(o);d=datetime.date.fromisoformat(date).toordinal()
  park=exception92.get(src.split()[-1],normal92.get(s+h,h))
  if day.toordinal()-d>560:
   el=st[0];delta=12*(int(x>y)-sigmoid((el[h]-el[o]+24)*math.log(10)/400))
   el[h]+=delta;el[o]-=delta;st[2][park].append(x+y-9)
  else:update92(st,d,h,o,x,y,park,lines92(db,i))
 if season is None:raise ValueError('Sync MLB archive first')
 for date,raw in c.execute("select day,body from mlb92 where day>='2027-01-01' and day<? order by day,uid",(str(day),)):
  if season!=date[:4]:reset92(st);season=date[:4]
  update92(st,datetime.date.fromisoformat(date).toordinal(),*json.loads(raw))
 if season!=str(day.year):reset92(st)
 return st
def cycle92(db,c,day):
 grade92(c)
 if day.month in (1,2,12):return 'Offseason · archive available'
 url='https://statsapi.mlb.com/api/v1/schedule?sportId=1&startDate='+str(day.year)+'-03-01&endDate='+str(day)+'&gameTypes=R,F,D,L,W&fields=dates,games,gamePk,officialDate,status,abstractGameState,detailedState,teams,home,away,score,team,id,venue,gameType'
 done={row[0] for row in c.execute('select uid from mlb92')}
 missing=[g for dt in data85(url)['dates'] for g in dt['games'] if g['officialDate']<=str(day) and g['status']['detailedState'] in ('Final','Game Over','Completed Early') and str(g['gamePk']) not in done]
 failures=0
 for g in missing[:12]:
  if monitor.pause.is_set() or off83.exists():return 'Paused'
  try:
   body=final92(g)
   with c:c.execute('insert or ignore into mlb92 values(?,?,?)',(str(g['gamePk']),g['officialDate'],json.dumps(body)))
   done.add(str(g['gamePk']))
  except Exception:failures+=1
 grade92(c)
 pending=sum(g['officialDate']<str(day) and str(g['gamePk']) not in done for g in missing)
 blocked={team for g in missing if g['officialDate']<str(day) and str(g['gamePk']) not in done for team in clubsFor92(g)}
 board=data85('https://statsapi.mlb.com/api/v1/schedule?sportId=1&date='+str(day)+'&hydrate=probablePitcher,weather')
 st=None;saved=0
 for dt in board['dates']:
  for g in dt['games']:
   uid=str(g['gamePk']);start=parse83(g['gameDate']);status=g['status']
   if g['officialDate']!=str(day) or g['gameType'] not in ('R','F','D','L','W') or status['abstractGameState']!='Preview' or status['detailedState'] not in ('Scheduled','Pre-Game','Warmup') or status.get('startTimeTBD') or start<=utc83():continue
   old=c.execute('select stamp,start from forecasts89 where league=108 and uid=?',(uid,)).fetchone()
   if locked96(c,108,uid):continue
   if old and (utc83()>=parse83(old[1]) or (start-utc83()).total_seconds()>10800):continue
   if st is None:st=history92(db,c,day)
   h,o=clubsFor92(g)
   if h in blocked or o in blocked:continue
   if min(len(st[1][t]) for t in (h,o))<10:continue
   orders=[set(),set()]
   if (start-utc83()).total_seconds()<=10800:
    try:
     for j,b in enumerate(lineup92(g)):
      order={key92(p) for p in b.get('battingOrder',[])}
      if len(order)==9:orders[j]=order
    except Exception:pass
   raw=project92(st,g,orders)
   raw['team'][0]=match99(db,c,109 if raw['full'] else 108,day,h,o,raw['team'][0])
   now=utc83()
   if now>=start or today83()!=day or monitor.pause.is_set():continue
   if old and retry96(c,108,uid,start.isoformat()):
    close96(c,108,uid,start.isoformat(),day,h,o,raw)
    continue
   with c:
    c.execute('insert or ignore into first92 values(?,?,?)',(uid,now.isoformat(),json.dumps(raw)))
    c.execute('insert into forecasts89 values(108,?,?,?,?,?,?,?,null) on conflict(league,uid) do update set stamp=excluded.stamp,raw=excluded.raw,start=excluded.start where forecasts89.result is null and forecasts89.start>excluded.stamp and forecasts89.day=excluded.day and not exists(select 1 from final96 where league=108 and uid=excluded.uid)',(uid,str(day),start.isoformat(),now.isoformat(),h,o,json.dumps(raw)))
   close96(c,108,uid,start.isoformat(),day,h,o,raw)
   saved+=1
 return f'Schedule checked · {saved} refreshed · {pending} prior reports pending · {failures} report errors'
names93=['Premier League', 'EFL Championship', 'EFL League One', 'EFL League Two', 'English National League', 'FA Cup', 'EFL Cup', 'La Liga', 'La Liga 2', 'Copa del Rey', 'Serie A', 'Serie B', 'Serie C', 'Coppa Italia', 'Bundesliga', '2. Bundesliga', 'DFB-Pokal', 'Ligue 1', 'Ligue 2', 'Liga Portugal', 'Liga Portugal 2', 'Taça de Portugal', 'Scottish Premiership', 'Scottish Championship', 'Eredivisie', 'KNVB Cup', 'Belgian Pro League', 'Süper Lig', 'TFF 1. Lig', 'Danish Superliga', 'Ekstraklasa', 'Israeli Premier League', 'Liga Leumit', 'Swiss Super League', 'Croatian HNL', 'Super League Greece', 'Eliteserien', 'UEFA Champions League', 'UEFA Europa League', 'UEFA Conference League', 'UEFA Nations League', 'UEFA European Championship', 'MLS', 'USL Championship', 'NWSL', 'Liga MX', 'Leagues Cup', 'CONCACAF Nations League', 'CONCACAF Gold Cup', 'Brasileiro Série A', 'Brasileiro Série B', 'Copa do Brasil', 'Argentine Primera División', 'Colombian Liga DIMAYOR', 'Chilean Liga de Primera', 'Paraguayan Primera División', 'Venezuelan Liga FUTVE', 'Ecuador LigaPro', 'Copa América', 'Saudi Pro League', 'UAE Pro League', 'A-League Men', 'A-League Women', 'Indian Super League', 'Indonesian Super League', 'Thai League 1', 'Malaysia Super League', 'Hong Kong Premier League', 'AFC Asian Cup', 'Egyptian Premier League', 'Moroccan Botola Pro', 'South African Premiership', 'AFCON', 'FIFA World Cup', 'FIFA Women’s World Cup', 'FIFA Club World Cup']
ids93={'700': (0, 'eng.1'), '3916': (3, 'eng.4'), '3915': (2, 'eng.3'), '3914': (1, 'eng.2'), '3918': (5, 'eng.fa'), '3917': (4, 'eng.5'), '3920': (6, 'eng.league_cup'), '740': (7, 'esp.1'), '3951': (9, 'esp.copa_del_rey'), '3921': (8, 'esp.2'), '730': (10, 'ita.1'), '3931': (11, 'ita.2'), '3927': (15, 'ger.2'), '720': (14, 'ger.1'), '3954': (16, 'ger.dfb_pokal'), '3956': (13, 'ita.coppa_italia'), '710': (17, 'fra.1'), '20922': (21, 'por.taca.portugal'), '3926': (18, 'fra.2'), '715': (19, 'por.1'), '3940': (23, 'sco.2'), '3957': (25, 'ned.cup'), '735': (22, 'sco.1'), '725': (24, 'ned.1'), '3946': (27, 'tur.1'), '3913': (29, 'den.1'), '3955': (35, 'gre.1'), '3901': (26, 'bel.1'), '3960': (36, 'nor.1'), '20296': (39, 'uefa.europa.conf'), '776': (38, 'uefa.europa'), '775': (37, 'uefa.champions'), '4002': (43, 'usa.usl.1'), '770': (42, 'usa.1'), '2395': (40, 'uefa.nations'), '781': (41, 'uefa.euro'), '8301': (44, 'usa.nwsl'), '760': (45, 'mex.1'), '19267': (47, 'concacaf.nations.league'), '19425': (46, 'concacaf.leagues.cup'), '630': (49, 'bra.1'), '4004': (48, 'concacaf.gold'), '4007': (50, 'bra.2'), '8306': (51, 'bra.copa_do_brazil'), '3934': (55, 'par.1'), '640': (54, 'chi.1'), '745': (52, 'arg.1'), '650': (53, 'col.1'), '780': (58, 'conmebol.america'), '21231': (59, 'ksa.1'), '660': (57, 'ecu.1'), '3949': (56, 'ven.1'), '18992': (62, 'aus.w.1'), '3906': (61, 'aus.1'), '20219': (68, 'afc.asian.cup'), '8316': (63, 'ind.1'), '3937': (71, 'rsa.1'), '795': (74, 'fifa.wwc'), '606': (73, 'fifa.world'), '3908': (72, 'caf.nations'), '5501': (75, 'fifa.cwc')}

import gzip
from concurrent.futures import ThreadPoolExecutor
base93='https://site.api.espn.com/apis/site/v2/sports/soccer/'
def fetch93(url):
 with urllib.request.urlopen(url,timeout=18) as f:
  raw=f.read(16000001)
  if len(raw)>16000000:raise ValueError('Oversized response')
 if raw.startswith(bytes([31,139])):raw=gzip.decompress(raw)
 return raw if url.endswith('.csv') else json.loads(raw)
def storage93():
 c=sqlite3.connect('soccer-history.sqlite',timeout=15)
 c.executescript("""create table if not exists days(d text primary key,checked real);
 create table if not exists matches(uid text primary key,l integer,d text,yr text,h text,a text,x integer,y integer,meta text,body blob,team integer default 0,lineup integer default 0,players integer default 0,xg integer default 0,retry real default 0,error text);
 create index if not exists queue93 on matches(retry,d);
 create index if not exists league93 on matches(l,d);
 create table if not exists status(k text primary key,v text);""")
 return c
def pair93(c):
 by={x['homeAway']:x for x in c['competitors']}
 return [by[k] for k in ('home','away')]
def finished93(c):
 s=c['status']['type']
 return s.get('completed') and s.get('state')=='post' and s.get('name') in ('STATUS_FULL_TIME','STATUS_FINAL','STATUS_END_AFTER_EXTRA_TIME','STATUS_END_AFTER_PENALTY_SHOOTOUT','STATUS_FINAL_PEN','STATUS_FINAL_AET')
def schedule93(c,d,board):
 events=board['events']
 if not isinstance(events,list) or len(events)>=1000:raise ValueError('Schedule truncated')
 with c:
  for g in events:
   code=g['uid'].split('~')[1][2:]
   if code not in ids93:continue
   m=g['competitions'][0]
   if not finished93(m):continue
   h,a=pair93(m);uid=str(g['id'])
   if not uid.isdigit() or not all(str(v['score']).isdigit() for v in (h,a)):continue
   l,slug=ids93[code];date=parse83(m['date']).astimezone(east83).date()
   if date<datetime.date(2021,1,1) or date>today83():continue
   meta=json.dumps([slug,code,m['date'],str(h['id']),str(a['id']),m.get('venue',{}).get('fullName'),m['status']['type']['name']])
   c.execute("""insert into matches(uid,l,d,yr,h,a,x,y,meta) values(?,?,?,?,?,?,?,?,?)
   on conflict(uid) do update set d=excluded.d,x=excluded.x,y=excluded.y,meta=excluded.meta,body=null,retry=0,team=0,lineup=0,players=0,xg=0,error=null
   where matches.l=excluded.l and matches.h=excluded.h and matches.a=excluded.a and (matches.x!=excluded.x or matches.y!=excluded.y or matches.d!=excluded.d)""",(uid,l,str(date),str(g['season']['year']),h['team']['displayName'],a['team']['displayName'],int(h['score']),int(a['score']),meta))
  c.execute('insert or replace into days values(?,?)',(d,time.time()))
def report93(row,s):
 uid,x,y,meta=row;slug,code,start,h,a,_,_=json.loads(meta)
 header=s['header'];m=header['competitions'][0]
 if not finished93(m) or str(header['id'])!=uid or str(header['league']['id'])!=code or parse83(start).date()!=parse83(m['date']).date() or [(str(t['id']),int(t['score'])) for t in pair93(m)]!=[(h,x),(a,y)]:raise ValueError('Final or identity mismatch')
 teams={str(t['team']['id']):{z['name']:z['displayValue'] for z in t.get('statistics',[]) if z.get('displayValue') not in ('','-',None)} for t in s.get('boxscore',{}).get('teams',[])}
 squads={str(t['team']['id']):t for t in s.get('rosters',[])}
 data=[];flags=[]
 for tid in (h,a):
  z=teams.get(tid,{});t=squads.get(tid,{});lines={}
  for p in t.get('roster',[]):
   if not (p.get('starter') or p.get('subbedIn')):continue
   person=p['athlete'];stats={v['name']:v['value'] for v in p.get('stats',[]) if v.get('value') is not None}
   lines[str(person['id'])]=[person.get('displayName'),bool(p.get('starter')),(p.get('position') or {}).get('abbreviation'),stats]
  def numeric(k):
   try:return math.isfinite(float(z[k])) and float(z[k])>=0
   except (KeyError,TypeError,ValueError):return False
  flags.append([all(numeric(k) for k in ('totalShots','shotsOnTarget','wonCorners','possessionPct')),sum(r[1] for r in lines.values())==11,sum(all(k in r[3] for k in ('totalGoals','goalAssists','totalShots','shotsOnTarget')) for r in lines.values())>=11,any(numeric(k) for k in ('expectedGoals','xG','xg'))])
  data.append([z,t.get('formation'),lines])
 packed=zlib.compress(json.dumps([data,m.get('neutralSite'),s.get('keyEvents',[]),m['status']['type'],[t.get('linescores') for t in pair93(m)]],separators=(',',':')).encode())
 return [packed,*[int(all(v)) for v in zip(*flags)]]
def extra93(c,l,code):
 raw=fetch93('https://www.football-data.co.uk/new/'+code+'.csv')
 rows=[]
 for r in csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))):
  if not r['HG'].isdigit() or not r['AG'].isdigit():continue
  d=datetime.datetime.strptime(r['Date'],'%d/%m/%Y').date()
  if datetime.date(2021,1,1)<=d<=today83():rows.append(('|'.join((code,str(d),r['Home'],r['Away'])),l,str(d),r['Season'],r['Home'],r['Away'],int(r['HG']),int(r['AG']),'[]'))
 if not rows:raise ValueError('Empty archive')
 with c:
  c.executemany('insert or ignore into matches(uid,l,d,yr,h,a,x,y,meta,retry) values(?,?,?,?,?,?,?,?,?,1e12)',rows)
  c.execute('insert or replace into status values(?,?)',(code,str(today83())))
sb93='https://raw.githubusercontent.com/statsbomb/open-data/master/data/'
seasons93=[(73,43,106),(74,72,107),(41,55,282),(58,223,282),(72,1267,107),(63,1238,108),(14,9,281),(17,7,235),(17,7,108),(42,44,107),(44,49,107)]
def addsb93(c,l,comp,season):
 games=fetch93(sb93+f'matches/{comp}/{season}.json')
 if not games:raise ValueError('No StatsBomb games')
 with c:
  for g in games:
   if g['competition']['competition_id']!=comp or g['season']['season_id']!=season:raise ValueError('Competition mismatch')
   if g['match_status']!='available':continue
   h,a=g['home_team'],g['away_team']
   c.execute('insert or ignore into matches(uid,l,d,yr,h,a,x,y,meta) values(?,?,?,?,?,?,?,?,?)',('sb'+str(int(g['match_id'])),l,g['match_date'],g['season']['season_name'],h['home_team_name'],a['away_team_name'],g['home_score'],g['away_score'],json.dumps([h['home_team_id'],a['away_team_id']])))
  c.execute('insert or replace into status values(?,?)',('sb'+str(comp)+'-'+str(season),'ok'))
def event93(row,events):
 ids=json.loads(row[3]);z=[{},{}];people=[{},{}];shots=[];goals=[0,0];ends=set()
 assists={ev['id']:ev['player']['id'] for ev in events if ev.get('type',{}).get('name')=='Pass' and 'player' in ev}
 for event in events:
  if event['period']>4:continue
  k=event['type']['name'];i=ids.index(event['team']['id'])
  if k=='Half End':ends.add(event['period'])
  if k=='Starting XI':
   for p in event['tactics']['lineup']:people[i][p['player']['id']]=[p['player']['name'],True,p['position']['name'],{}]
  if 'player' in event:
   p=event['player'];stats=people[i].setdefault(p['id'],[p['name'],False,None,{}])[3]
   if k in ('Interception','Block','Clearance','Ball Recovery','Pressure','Goal Keeper'):
    stats[k]=stats.get(k,0)+1
  if k=='Own Goal For':goals[i]+=1
  if k=='Shot':
   shot=event['shot'];v=float(shot['statsbomb_xg'])
   if not 0<=v<=1:raise ValueError('Invalid xG')
   goal=shot['outcome']['name']=='Goal';goals[i]+=int(goal)
   shots.append([i,event['player']['id'],event['minute'],v,shot['outcome']['name'],shot['type']['name'],event.get('location'),shot.get('end_location')])
   assister=assists.get(shot.get('key_pass_id'))
   if assister in people[i]:
    creator=people[i][assister][3];creator['Shot-assisted xG']=creator.get('Shot-assisted xG',0)+v
   for rec in [z[i],stats]:
    for label,val in [('xG',v),('Shots',1),('Goals',int(goal))]:rec[label]=rec.get(label,0)+val
 if 2 not in ends or goals!=list(row[1:3]) or not shots:raise ValueError('Incomplete events or score mismatch')
 data=[[z[i],None,people[i]] for i in range(2)]
 return [zlib.compress(json.dumps([data,None,shots]).encode()),0,int(all(sum(p[1] for p in side.values())==11 for side in people)),0,int(all('xG' in t for t in z))]

def task93(job):
 kind,key,url=job
 try:
  obj=fetch93(url)
  return kind,key,(event93(key,obj) if key[0].startswith('sb') else report93(key,obj)) if kind=='report' else obj,None
 except Exception as ex:return kind,key,None,str(ex)[:130]
def batch93(c,pool):
 now=time.time();today=today83()
 days=dict(c.execute('select d,checked from days'))
 bad=dict(c.execute("select substr(k,4),cast(v as real) from status where k like 'bad%'"))
 dates=[]
 for i in range((today-datetime.date(2021,1,1)).days+1):
  d=(today-datetime.timedelta(days=i)).strftime('%Y%m%d')
  if bad.get(d,0)>now:continue
  if d not in days or i<=3 and days[d]<now-21600:dates.append(d)
  if len(dates)>=3:break
 jobs=[('day',d,base93+'all/scoreboard?dates='+d+'&limit=1000') for d in dates[:3]]
 for row in c.execute("select uid,x,y,meta from matches where retry<? and uid not like 'sb%' order by d desc,uid limit 15",(now,)):
  jobs.append(('report',row,base93+json.loads(row[3])[0]+'/summary?event='+row[0]))
 for row in c.execute("select uid,x,y,meta from matches where retry<? and uid like 'sb%' order by d desc limit 2",(now,)):
  jobs.append(('report',row,sb93+'events/'+row[0][2:]+'.json'))
 if not jobs:return 1800
 failures=[]
 for kind,key,value,err in pool.map(task93,jobs):
  if kind=='day':
   if not err:
    try:schedule93(c,key,value)
    except Exception as ex:err=str(ex)
   if err:
    with c:c.execute('insert or replace into status values(?,?)',('bad'+key,str(time.time()+21600)))
   else:
    with c:c.execute('delete from status where k=?',('bad'+key,))
  else:
   with c:
    if err:c.execute('update matches set retry=?,error=? where uid=?',(now+21600,err,key[0]))
    else:
     retry=1e12 if all(value[1:4]) or key[0].startswith("sb") else now+2592000
     before=c.execute('select team,lineup,players,xg from matches where uid=?',(key[0],)).fetchone()
     if before and any(a>b for a,b in zip(before,value[1:])):
      c.execute("update matches set retry=?,error='Less complete refresh · original kept' where uid=?",(now+604800,key[0]))
     else:c.execute('update matches set body=?,team=?,lineup=?,players=?,xg=?,error=null,retry=? where uid=? and x=? and y=? and meta=?',(*value,retry,*key))
  if err:failures.append(err)
 with c:c.execute('insert or replace into status values("last",?)',(str(datetime.datetime.now())[:16]+' · '+(str(len(failures))+' errors · '+failures[0] if failures else 'Saved batch'),))
 return 900 if any('429' in e or '403' in e for e in failures) or len(failures)==len(jobs) else 2

flag93=Path('soccer-history.enabled')
# Rebuildable cross-source index. All source databases remain independent.
tm94=dict(zip('GB1 FAC CGB ES1 CDR IT1 CIT L1 DFB FR1 PO1 POCP SC1 NL1 NLP BE1 TR1 DK1 PL1 C1 GR1 NO1 CL EL UCOL EURO MLS1 MEX1 BRA1 ARG1 COL1 COPA SA1 AUS1 AFAC AFCN FIWC KLUB'.split(),[0,5,6,7,9,10,13,14,16,17,19,21,22,24,25,26,27,29,30,33,35,36,37,38,39,41,42,45,49,52,53,58,59,61,68,72,73,75]))
import zipfile
folders95={0:'EPL',7:'La_Liga',10:'Serie_A',14:'Bundesliga',17:'Ligue_1'}
div95=dict(zip('IT3A IT3B IT3C PO2 TR2 PL1 ISR1 ISR2 C1 KR1 UAE1 IN1L THA1 MYS1 HGKG EGY1 MAR1'.split(),[12,12,12,20,28,30,31,32,33,34,60,64,65,66,67,69,70]))
codes95=dict(zip('ENG-PL ENG-CH ENG-FAC ENG-EFL ESP-LL ESP-CDR ITA-SA ITA-CI GER-BL GER-DFB FRA-L1 POR-LP SCO-PR NED-ED UEFA-CL UEFA-EL UEFA-ECL UEFA-NL USA-MLS MEX-LMX BRA-SA ARG-PD AUS-AL'.split(),[0,1,5,6,7,9,10,13,14,16,17,19,22,24,37,38,39,40,42,45,49,52,61]))
def file95(ref,path):
 with urllib.request.urlopen('https://www.kaggle.com/api/v1/datasets/download/'+ref,timeout=90) as resp,path.open('wb') as out:
  while True:
   if not flag93.exists() or monitor.pause.is_set():raise ValueError('Paused')
   b=resp.read(1024**2)
   if not b:break
   out.write(b)
   if out.tell()>180000000:raise ValueError('Unexpected file size')
def csv95(z,n,sep=','):
 if z.getinfo(n).file_size>300000000:raise ValueError('Unexpected CSV size')
 with io.TextIOWrapper(z.open(n),encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f,delimiter=sep,strict=True)
def seasons95(c,path):
 rows=[];players=set();names={}
 with zipfile.ZipFile(path) as z:
  for r in csv95(z,'player_performances/player_performances.csv'):
   code=r['competition_id'];season=r['season_name']
   if code not in div95 or not re.fullmatch('2[1-6]/2[2-7]|202[1-6]',season):continue
   if not r['nb_on_pitch'].isdigit() or int(r['nb_on_pitch'])<1:continue
   pid=r['player_id'];players.add(pid)
   rows.append((div95[code],season,code,r['team_name'],pid,r['nb_on_pitch'],r['minutes_played'],r['goals'],r['assists'],r['yellow_cards'],r['direct_red_cards']))
  for r in csv95(z,'player_profiles/player_profiles.csv'):
   if r['player_id'] in players:names[r['player_id']]=re.sub(r' [(][0-9]+[)]$','',r['player_name'])
 if len(rows)<500 or not names:raise ValueError('Incomplete season archive')
 with c:
  c.execute('delete from totals95')
  c.executemany('insert into totals95 values(?,?,?,?,?,?,?,?,?,?,?,?)',[(*r,names.get(r[4]) or 'ID '+r[4]) for r in rows])
def xg95(c,path):
 with zipfile.ZipFile(path) as z:
  for l,folder in folders95.items():
   root='understats/'+folder+'/';games={};seen=set()
   for r in csv95(z,root+'match_info.csv',',' if l in (10,17) else ';'):
    day=r['date'][:10]
    if not '2021-01-01'<=day<=str(today83()):continue
    if not all(usable94(r[k+'_xg']) and r[k+'_goals'].isdigit() for k in 'ha'):continue
    sides=[]
    for k in 'ha':
     stats={label:r[k+'_'+field] for field,label in [('xg','xG'),('shot','Shots'),('shotOnTarget','On target'),('deep','Deep completions'),('ppda','PPDA')] if usable94(r[k+'_'+field])}
     sides.append([stats,None,{}])
    games[r['id']]=(r,sides,[])
   for s in csv95(z,root+'shot_data.csv',',' if l in (10,17) else ';'):
    if s['match_id'] not in games or s['id'] in seen:continue
    r,sides,shots=games[s['match_id']]
    if s['date'][:10]!=r['date'][:10] or s['h_team']!=r['team_h'] or s['a_team']!=r['team_a'] or s['h_a'] not in ('h','a') or not usable94(s['xG']) or float(s['xG'])>1:continue
    seen.add(s['id']);j=int(s['h_a']=='a')
    shots.append([j,s['minute'],s['player'],s['xG'],s['X'],s['Y'],s['result'],s['situation'],s['player_assisted']])
    if s['result']=='OwnGoal':continue
    stats=sides[j][2].setdefault(s['player_id'],[s['player'],None,None,{}])[3]
    stats['Shots']=stats.get('Shots',0)+1;stats['xG']=round(stats.get('xG',0)+float(s['xG']),5)
   if not games:raise ValueError('No xG for '+folder)
   with c:
    for uid,(r,sides,shots) in games.items():
     c.execute('insert or replace into extras95 values(?,?,?,?,?,?,?,?,?)',('Understat','us'+uid,l,r['date'][:10],r['team_h'],r['team_a'],int(r['h_goals']),int(r['a_goals']),zlib.compress(json.dumps([sides,shots]).encode())))
def verify95(c,path):
 rows=[]
 with path.open(encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f,strict=True):
   if r['comp_key'] not in codes95 or not all(r[k].isdigit() for k in ['ft_home','ft_away']):continue
   d=str(parse83(r['kickoff_utc']).astimezone(east83).date())
   if not '2021-01-01'<=d<=str(today83()):continue
   info={k:r[k] for k in ['kickoff_utc','stage','ht_home','ht_away','aet_home','aet_away','pen_home','pen_away','neutral']}
   rows.append(('Check','chk'+r['match_id'],codes95[r['comp_key']],d,r['home_team'],r['away_team'],int(r['ft_home']),int(r['ft_away']),zlib.compress(json.dumps(info).encode())))
 if len(rows)<1000:raise ValueError('Incomplete results')
 with c:c.executemany('insert or replace into extras95 values(?,?,?,?,?,?,?,?,?)',rows)
def imports95(c):
 state=dict(c.execute('select k,v from status'))
 for k,fn,ref in [('xG',xg95,'mexwell/understat-database'),('Seasons',seasons95,'xfkzujqjvx97n/football-datasets'),('Checks',verify95,'archangel0x01/football-odds-movements-2018-2026/matches.csv')]:
  if state.get(k)=='Loaded' or time.time()-state.get('try'+k,0)<21600:continue
  if not flag93.exists() or monitor.pause.is_set():break
  path=Path('archive95-'+k+'.tmp')
  try:
   with c:c.execute('insert or replace into status values(?,?)',(k,'Loading'))
   file95(ref,path);fn(c,path)
   with c:c.executemany('insert or replace into status values(?,?)',[(k,'Loaded'),('built',0)])
  except Exception as ex:
   with c:c.executemany('insert or replace into status values(?,?)',[(k,'Retry pending · '+str(ex)[:80]),('try'+k,time.time())])
  finally:path.unlink(missing_ok=True)
def seasonpanel95(c,l,q):
 options=list(c.execute('select season,count(*) from totals95 where l=? group by season order by season desc',(l,)))
 if not options:return ''
 season=q.get('season95',options[0][0])
 out='<h3>Historical player totals</h3><p>Historical snapshot through September 2025. Coverage varies by club and season, especially 2025–26. These rows are excluded from match counts and pregame data. Missing values are unknown.</p>'
 for s,n in options:out+=f'<a href="?joined94={l}&amp;season95={e(s)}">{e(s)} · {n}</a> '
 rows=c.execute('select club,name,apps,mins,goals,assists,yellow,red from totals95 where l=? and season=? order by club,cast(mins as real) desc',(l,season))
 return out+'<details><summary>Players · '+e(season)+'</summary>'+table(['Club','Player','Games','Minutes','Goals','Assists','YC','Direct RC'],[[e(x or '—') for x in r] for r in rows])+'</details>'

def open94():
 c=sqlite3.connect('soccer-unified.sqlite',timeout=20)
 c.executescript('''create table if not exists supplement(uid text primary key,l,d,h,a,x,y,body);
 create table if not exists totals95(l,season,code,club,pid,apps,mins,goals,assists,yellow,red,name);
 create table if not exists extras95(src,uid primary key,l,d,h,a,x,y,body);
 create index if not exists ix95 on extras95(l);
 create index if not exists is95 on totals95(l);
 create index if not exists ts94 on supplement(l);
 create table if not exists unified(id text primary key,l,d,h,a,x,y,refs,core,xi,players,xg,mins,referee);
 create index if not exists idx94 on unified(l,d);
 create table if not exists review(l,d,h,a,x,y,src,reason);
 create table if not exists status(k text primary key,v);
 create table if not exists soccer99(l,u,h,a,k,stamp,p,q,primary key(l,u,k));
 create table if not exists previews(uid,stamp,l,kickoff,h,a,body,primary key(uid,stamp));''')
 return c
def download94(k):
 path=Path('soccer-'+k+'.tmp')
 url='https://www.kaggle.com/api/v1/datasets/download/davidcariboo/player-scores/'+k+'.csv'
 try:
  with urllib.request.urlopen(url,timeout=90) as f,path.open('wb') as out:
   while True:
    if not flag93.exists() or monitor.pause.is_set():raise ValueError('Paused')
    chunk=f.read(1024**2)
    if not chunk:break
    out.write(chunk)
    if out.tell()>(800000000 if k=='game_lineups' else 500000000):raise ValueError('Unexpected archive size')
  with path.open('rb') as f:magic=f.read(2)
  with (gzip.open if magic==bytes([31,139]) else open)(path,'rt',encoding='utf-8-sig',newline='') as src:
   for i,r in enumerate(csv.DictReader(src,strict=True)):
    if i%10000==0 and (not flag93.exists() or monitor.pause.is_set()):raise ValueError('Paused')
    yield r
 finally:path.unlink(missing_ok=True)
tm94['KR1']=34
def enrich98(games,rows):
 pending={}
 for p in rows:
  uid=p['game_id']
  if uid not in games or p['type']!='starting_lineup':continue
  r,people=games[uid]
  if p['date']!=r['date']:continue
  clubs=[r['home_club_id'],r['away_club_id']]
  if p['club_id'] not in clubs:continue
  s=clubs.index(p['club_id']);pid=p['player_id']
  pending.setdefault((uid,s),{})[pid]=p['position']
 valid=0
 for (uid,s),xi in pending.items():
  team=games[uid][1][s]
  if len(xi)!=11 or not xi.keys()<=team.keys() or any(not team[pid][0] for pid in xi):continue
  for pid,p in team.items():
   p[1]=pid in xi;p[2]=xi.get(pid)
  valid+=1
 return valid
def import94(c):
 games={}
 for r in download94('games'):
  if r['competition_id'] not in tm94 or not '2021-01-01'<=r['date']<=str(today83()):continue
  if not all(r[t+'_club_goals'].isdigit() and r[t+'_club_name'] for t in ('home','away')):continue
  games[r['game_id']]=(r,[{},{}])
 if len(games)<5000:raise ValueError('Incomplete fixtures file')
 for p in download94('appearances'):
  g=games.get(p['game_id'])
  if not g:continue
  r,people=g
  if r['date']!=p['date'] or r['competition_id']!=p['competition_id']:continue
  clubs=[r['home_club_id'],r['away_club_id']]
  if p['player_club_id'] not in clubs or not p['player_name'] or not p['player_id']:continue
  z={k:int(p[v]) for k,v in zip(['Minutes','Goals','Assists','Yellow','Red'],['minutes_played','goals','assists','yellow_cards','red_cards']) if p[v] and p[v].isdigit()}
  if z.get('Minutes',0)>0:people[clubs.index(p['player_club_id'])][p['player_id']]=[p['player_name'],None,None,z]
 try:
  valid=enrich98(games,download94('game_lineups'))
  if not valid:raise ValueError('No verified starters')
  status=f'{valid:,} team lineups verified'
 except Exception as ex:
  status='Lineup retry pending · '+str(ex)[:80]
  if flag93.exists() and not monitor.pause.is_set() and c.execute("select 1 from status where k='lineups98' and v like '%verified'").fetchone():raise
 if not flag93.exists() or monitor.pause.is_set():raise ValueError('Paused')
 if sum(all(len(t)>=11 for t in b) for r,b in games.values())<len(games)*.6:raise ValueError('Incomplete player file')
 with c:
  c.execute("insert or replace into status values('lineups98',?)",(status,))
  for uid,(r,people) in games.items():
   sides=[[{},r[k+'_club_formation'],people[j]] for j,k in enumerate(('home','away'))]
   info={k:r[k] for k in ['stadium','referee','home_club_manager_name','away_club_manager_name','round']}
   c.execute('insert or replace into supplement values(?,?,?,?,?,?,?,?)',('tm'+uid,tm94[r['competition_id']],r['date'],r['home_club_name'],r['away_club_name'],int(r['home_club_goals']),int(r['away_club_goals']),zlib.compress(json.dumps([sides,info]).encode())))
  c.execute("insert or replace into status values('download',?)",(time.time(),))
@functools.lru_cache(maxsize=40000)
def key94(n):
 return ''.join(x for x in unicodedata.normalize('NFKD',str(n or '').casefold()) if x.isalnum())
def local94(db,i):
 sides=[[{},None,{}],[{},None,{}]]
 for side,z in db.execute('select side,stats from team_stats where game=?',(i,)):
  if side in ('H','A'):sides[int(side=='A')][0]=json.loads(z)
 for side,p,name,z in db.execute('select side,player_id,name,stats from player_stats where game=?',(i,)):
  if side not in ('H','A'):continue
  s=json.loads(z);starter=str(s.get('Starter','')).lower()
  sides[int(side=='A')][2][str(p or name)]=[name,True if starter in ('true','1','yes') else False if starter in ('false','0','no') else None,s.get('Position'),s]
 return sides
def usable94(v):
 try:return 0<=float(v)<float('inf')
 except (TypeError,ValueError):return False
def flags94(sides):
 flags=[]
 for z,_,people in sides:
  flags.append([all(usable94(z.get(k)) for k in ('Shots','On target','Corners','Possession %')),sum(p[1] is True for p in people.values())==11,sum(all(usable94(p[3].get(k)) for k in ('Goals','Assists','Shots','SOT')) for p in people.values())>=11,usable94(z.get('xG')),sum(usable94(p[3].get('Minutes')) and float(p[3]['Minutes'])>0 for p in people.values())>=11])
 return list(map(int,map(all,zip(*flags))))
def combine94(c,db,history,l):
 # Match only within a competition. Learn one-to-one spellings from distinct unique score dates.
 groups=collections.defaultdict(list)
 for i,d,h,a,x,y in db.execute("select id,day,home,away,h,a from games where league=? and (day>='2021-01-01' or date(day) is null)",(l,)):
  groups['Atlas'].append((str(i),d,h,a,x,y,None))
 for uid,d,h,a,x,y,t,b,p,g in history.execute('select uid,d,h,a,x,y,team,lineup,players,xg from matches where l=?',(l,)):
  src='StatsBomb' if uid.startswith('sb') else 'Football-Data' if '|' in uid else 'ESPN'
  groups[src].append((uid,d,h,a,x,y,[t,b,p,g,0,0]))
 for uid,d,h,a,x,y in c.execute('select uid,d,h,a,x,y from supplement where l=?',(l,)):
  groups['TM'].append((uid,d,h,a,x,y,None))
 result=[];issues=[];byday=collections.defaultdict(list);undated=False
 for source,uid,d,h,a,x,y in c.execute('select src,uid,d,h,a,x,y from extras95 where l=?',(l,)):
  groups[source].append((uid,d,h,a,x,y,[0,0,0,int(source=='Understat'),0,0]))
 for src in ['Atlas','ESPN','Football-Data','StatsBomb','TM','Understat','Check']:
  batch=groups[src]
  if not batch:continue
  def sig(rows):
   ans=collections.defaultdict(list)
   for _,d,h,a,x,y,*_ in rows:ans[d,x,y].append((key94(h),key94(a)))
   return ans
  prev=sig(result);new=sig(batch);votes=collections.defaultdict(collections.Counter)
  for k in prev.keys() & new.keys():
   if len(prev[k])==len(new[k])==1:
    for u,v in zip(new[k][0],prev[k][0]):votes[u][v]+=1
  alias={u:next(iter(v)) for u,v in votes.items() if len(v)==1 and sum(v.values())>=3}
  counts=collections.Counter(alias.values());known={key94(n) for r in result for n in r[2:4]}
  def name(n):
   u=key94(n);v=alias.get(u)
   return v if u not in known and v and counts[v]==1 else u
  for uid,d,h,a,x,y,f in batch:
   def hold(msg):issues.append((l,d,h,a,x,y,src+' '+uid,msg))
   try:dt=datetime.date.fromisoformat(d)
   except (ValueError,TypeError):undated=True;hold('Undated');continue
   if x is None or y is None or not name(h) or not name(a) or name(h)==name(a):hold('Incomplete identity');continue
   near=[r for offset in (-1,0,1) for r in byday[(dt+datetime.timedelta(days=offset)).isoformat()]]
   exact=[r for r in near if (name(h),name(a))==(key94(r[2]),key94(r[3]))]
   if exact:
    r=exact[0]
    if len(exact)!=1 or src in r[6]:hold('Ambiguous or duplicate');continue
    if [x,y]!=r[4:6]:hold('Score conflict');continue
   else:
    if src in ('Check','Understat'):hold('No matching fixture');continue
    if src!='Atlas' and (undated or any({name(h),name(a)} & {key94(r[2]),key94(r[3])} or (r[4:6]==[x,y] and src not in r[6]) for r in near)):hold('Verify teams or date');continue
    r=[src+':'+uid,d,h,a,x,y,{},[0]*6];result.append(r);byday[d].append(r)
   if src=='Atlas':f=flags94(local94(db,int(uid)))+[0]
   if src=='TM':
    sides,info=json.loads(zlib.decompress(c.execute('select body from supplement where uid=?',(uid,)).fetchone()[0]))
    f=flags94(sides)+[int(bool(info.get('referee')))]
   r[6][src]=uid;r[7]=list(map(max,r[7],f))
 with c:
  c.execute('delete from review where l=?',(l,));c.execute('delete from unified where l=?',(l,))
  c.executemany('insert into review values(?,?,?,?,?,?,?,?)',issues)
  c.executemany('insert into unified values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',[(k,l,d,h,a,x,y,json.dumps(refs),*f) for k,d,h,a,x,y,refs,f in result])
def preview94(c,g,s,l):
 m=s['header']['competitions'][0];now=utc83()
 if str(s['header']['id'])!=str(g['id']) or m['status']['type']['state']!='pre' or parse83(m['date'])<=now or m['date']!=g['date']:return
 if ids93.get(str(s['header']['league']['id']),(-1,))[0]!=l:return
 sides=pair93(m)
 if [str(p['id']) for p in sides]!=[str(p['id']) for p in pair93(g['competitions'][0])]:return
 data={};info=s.get('gameInfo') or {}
 for key in ['weather','officials','injuries','suspensions','venue']:
  val=info.get(key) or s.get(key) or m.get(key)
  if val:data[key]=val
 for t in s.get('rosters') or []:
  starters=[p['athlete']['displayName'] for p in t.get('roster',[]) if p.get('starter')]
  if len(set(starters))==11:data[t['homeAway']+' XI']=starters
 with c:c.execute('insert or ignore into previews values(?,?,?,?,?,?,?)',(str(g['id']),now.isoformat(),l,m['date'],*[t['team']['displayName'] for t in sides],json.dumps(data)))
def scan94(c):
 jobs=[];visited=set()
 for offset in [0,1]:
  day=(today83()+datetime.timedelta(days=offset)).strftime('%Y%m%d')
  for g in fetch93(base93+'all/scoreboard?dates='+day+'&limit=1000')['events']:
   code=g['uid'].split('~')[1][2:]
   if code not in ids93 or not str(g['id']).isdigit() or g['status']['type']['state']!='pre':continue
   left=(parse83(g['date'])-utc83()).total_seconds()
   if not 0<left<86400:continue
   stamp=c.execute('select max(stamp) from previews where uid=?',(str(g['id']),)).fetchone()[0]
   if stamp and (utc83()-parse83(stamp)).total_seconds()<(1200 if left<5400 else 21600):continue
   jobs.append((left if not stamp else left+600,g,ids93[code]))
 for _,g,(l,slug) in sorted(jobs,key=lambda x:x[0])[:25]:
  if not flag93.exists() or monitor.pause.is_set():break
  try:
   preview94(c,g,fetch93(base93+slug+'/summary?event='+str(g['id'])),l)
   if l in leagues99:visited.add(l)
  except Exception as ex:
   if getattr(ex,'code',0) in (403,429):raise
   with c:c.execute("insert or replace into status values('preview_error',?)",(str(ex)[:90],))
  time.sleep(.4)
 for l in visited:
  if not flag93.exists() or monitor.pause.is_set():break
  try:soccerlab98(c,{'soccer98':str(l)})
  except Exception as ex:log97(ex)
def run94():
 while True:
  if not flag93.exists() or monitor.pause.is_set():time.sleep(5);continue
  try:
   with closing(open94()) as c,closing(storage93()) as hist,closing(sqlite3.connect('file:atlas.sqlite?mode=ro',uri=True,timeout=15)) as db:
    def note(k,v):
     with c:c.execute('insert or replace into status values(?,?)',(k,v))
    if shutil.disk_usage('.').free<3*1024**3:raise ValueError('Below 3 GB free')
    state=dict(c.execute('select k,v from status'))
    imports95(c)
    state=dict(c.execute('select k,v from status'))
    if time.time()-state.get('built',0)>3600 or (state.get('dirty98',0)>state.get('built',0) and time.time()-state.get('built',0)>600):
     began98=time.time()
     for l in range(76):
      if not flag93.exists() or monitor.pause.is_set():break
      note('progress','Checking '+names93[l])
      combine94(c,db,hist,l)
     else:
      note('built',began98);note('progress','Last full check '+str(datetime.datetime.now())[:16])
    if not flag93.exists() or monitor.pause.is_set():continue
    if (time.time()-state.get('download',0)>7*86400 or 'verified' not in str(state.get('lineups98',''))) and time.time()-state.get('attempt',0)>21600:
     note('attempt',time.time());note('archive','Downloading results and minutes')
     try:
      import94(c);note('built',0);note('archive','Supplement loaded')
      continue
     except Exception as ex:note('archive','Supplement retry pending · '+str(ex)[:90])
    try:scan94(c);note('preview','Pregame check '+str(datetime.datetime.now())[:16])
    except Exception as ex:note('preview','Pregame retry pending · '+str(ex)[:90])
    note('failure','')
  except Exception as ex:
   with closing(open94()) as con,con:con.execute("insert or replace into status values('failure',?)",(str(ex)[:140],))
  for _ in range(300):
   if not flag93.exists():break
   time.sleep(1)
def view94(db,c,uid):
 row=c.execute('select l,d,h,a,x,y,refs from unified where id=?',(uid,)).fetchone()
 if not row:return 'Record unavailable · refresh the index'
 l,d,h,a,x,y,raw=row;refs=json.loads(raw)
 out=f'<a href="?joined94={l}">{e(names93[l])}</a><h2>{e(h)} {x}–{y} {e(a)}</h2><p>{e(d)}</p>'
 data={};lineage=[]
 with closing(storage93()) as hist:
  for src,k in refs.items():
   if src=='Atlas':
    data[src]=local94(db,int(k));lineage.append(f'<a href="?l={l}&amp;g={int(k)}">Original Atlas game</a>');continue
   if src in ('Check','Understat'):
    blob=c.execute('select body from extras95 where uid=?',(k,)).fetchone()
    if not blob:continue
    payload=json.loads(zlib.decompress(blob[0]));lineage.append(e(src+' '+k))
    if src=='Check':
     out+='<details><summary>Additional score check · matched</summary>'+e(' · '.join(f'{key} {value}' for key,value in payload.items() if value))+'</details>'
    else:
     data[src]=payload[0]
     out+='<details><summary>Understat · '+str(len(payload[1]))+' recorded shots</summary>'+table(['Side','Min','Shooter','xG','X','Y','Outcome','Situation','Assisted by'],[[e((h,a)[shot[0]]),*[e(v) for v in shot[1:]]] for shot in payload[1]])+'</details>'
    continue
   tm=src=='TM'
   rec=(c if tm else hist).execute('select body from '+('supplement' if tm else 'matches')+' where uid=?',(k,)).fetchone()
   lineage.append(e(src+' '+k))
   if not rec or not rec[0]:continue
   payload=json.loads(zlib.decompress(rec[0]));data[src]=payload[0]
   if tm:out+='<p>'+e(' · '.join(str(z) for z in payload[1].values() if z))+'</p>'
   if src=='StatsBomb':out+='<details><summary>Shot events · xG and available coordinates</summary>'+''.join('<p>'+e(str(shot))+'</p>' for shot in payload[2])+'</details>'
   if src=='ESPN':out+=f'<a href="?soccer93={l}&amp;match93={e(k)}">ESPN report</a>'
 out+='<p>'+' · '.join(lineage)+'</p>'
 for j,club in enumerate([h,a]):
  out+='<h3>'+e(club)+'</h3>';lines=collections.defaultdict(list)
  recent=list(c.execute('select d,h,a,x,y from unified where l=? and d<? and (h=? or a=?) order by d desc limit 5',(l,d,club,club)))
  if recent:
   gap=(datetime.date.fromisoformat(d)-datetime.date.fromisoformat(recent[0][0])).days
   out+=f'<details><summary>{gap} days since previous recorded game in this competition</summary>'+table(['Date','Home','Away','Score'],[[e(dt),e(home),e(away),e(str(s1)+'–'+str(s2))] for dt,home,away,s1,s2 in recent])+'</details>'
  for src,sides in data.items():
   stats,formation,people=sides[j]
   if stats or formation:out+='<p>'+e(src)+' · '+e(formation or '')+' '+e(' · '.join(str(k)+' '+str(v) for k,v in stats.items()))+'</p>'
   for pid,(name,starter,pos,z) in people.items():
    lines[key94(name)].append((src,pid,name,starter,pos,z))
  rendered=[]
  for key,items in sorted(lines.items()):
   separate=not key or len(key)<5 or len(set(it[0] for it in items))!=len(items) or len({it[3] for it in items if it[3]!=None})>1
   for group in ([[it] for it in items] if separate else [items]):
    rendered.append([e(group[0][2]),'<br>'.join(e(src+' '+pid) for src,pid,*_ in group),'<br>'.join(e(('Starter ' if starter else '')+str(pos or '')+' · '+' · '.join(str(k)+' '+str(v) for k,v in z.items() if v is not None)) for src,pid,name,starter,pos,z in group)])
  out+=table(['Player','Source ID','Reported values'],rendered)
 return out
domestic98=set(monitor.benchmarks)|{20,28,29,30,31,32,33,34,36,49,50,59,60,64,65,66,67,71}
leagues99={0,1,2,3,4,7,8,10,11,14,15,17,18,19,22,23,24,26,27,29,30,33,34,35,36,49,59}
trees99={0: [0.50457, 0.60106], 100: [0.63433, 0.222987], 101: [0.73968, 0.168189], 102: [0.7092, 0.188876], 103: [0.6886, 0.202477], 104: [0.66384, 0.210634], 105: [0.70649, 0.183819], 106: [0.76852, 0.151424], 107: [0.56393, 0.241063], 108: [0.54638, 0.246704], 109: [0.55893, 0.244978]}
powerfits103={0: [6576, 3304, 3286, 0.6038087208830057, 0.6035294881832776, False, 1, 0.5, [-0.0006076554066509657, -0.001610655176276077, -0.0008095593829309715, 4.606926010935023e-05, -0.0013710587446687597, -2.7945631922109796e-06, -0.0006366853109297937, 6.910921347170604e-05, -0.0018536499249713126, -0.01944935408539852, 0.00021285148007804924, -0.0008556286430403223, -0.09680260196233165, 0.0, 0.0, -0.003574896283873246, 4.413452202312649e-05, 0.29126332530610266, 34.44364021537647, 0.0022905310956452284], [0.37918684139729636, 0.5823767761476365, 0.264485040833476, 0.22977772012446696, 0.41908449449831786, 0.05057371016784814, 0.16608458473142268, 0.18449764490091047, 0.7599611300433128, 0.3615015235229669, 0.17129801352658555, 0.41102087297539747, 0.30034929448352304, 0.01, 0.01, 1.8893001237977056, 0.01, 0.24279354453029373, 15.455005791466814, 7.697439016636379], [[0.7388956327806406, -0.11078188224386495, 0.026559788023478397, -0.023311346598331954, -0.004639023329692289, -0.03249321216815794, 0.0006521050483886508, -0.004132209669022881, 0.02484456648479543, -0.09378190859008498, -0.003069523709677649, -0.0069843877428093955, 0.011983502168320975, 0.0, 0.0, -0.009093566917834939, -0.1703005700648078, 0.03795817497052367, -0.015042042401180056, -0.14868942549136122], [0.14067348727876455, -0.05037361213048659, -0.021746003354431196, 0.033531530523009216, -0.003937968528591481, 0.024666604890654396, 0.0001553708499108898, 0.013576193986078658, -0.018235725782300254, 0.021813392024340895, 0.010703766460754731, -0.052442194620070964, -0.025834901486317736, 0.0, 0.0, 0.00236671811063751, 0.46039610390374, -0.057456015151905016, 0.00919173185473793, -0.029049588241667076], [-0.8795691200593931, 0.16115549437435356, -0.004813784669051961, -0.010220183924672306, 0.008576991858289406, 0.007826607277510493, -0.0008074758982976828, -0.009443984317056946, -0.006608840702494111, 0.07196851656573763, -0.007634242751078747, 0.05942658236288489, 0.013851399318002331, 0.0, 0.0, 0.006726848807201386, -0.29009553383893083, 0.01949784018138073, 0.005850310546444964, 0.17773901373302797]], [0.2915247316263441, -0.1694742078576468, -0.12205052376874953]], 100: [268, 165, 175, 0.22260972701942058, 0.2161985406946054, False, 0.002, 0.75, [0.008582783282608957, 0.013305725849123002, 0.005483031084703064, -0.004309778707403944, 0.009635030779795465, -6.548685903194413e-05, 0.0006159000369653011, -0.0021521568315964403, -0.006323396567299007, -0.004091714784383356, -0.0004505138959585836, 0.009792809792107022, -0.08321569301541695, 0.01987353206865402, 0.0, 0.07046070460704607, 0.0, 0.24593426045460617, 16.43992773261066, 0.1078613891562165], [0.3136376571043725, 0.5328866667309613, 0.26295437297350205, 0.19197679424157765, 0.40017335619842564, 0.05275847591650533, 0.1527561809508888, 0.16965395009550324, 0.4109562473541611, 0.314848300946343, 0.01908327475801262, 0.35549062805289205, 0.2904815454907572, 0.1395656648025239, 0.01, 2.3731606893908235, 0.01, 0.19482962725787364, 10.144963515375089, 3.3247514087927095], [[0.0767708616242787, 0.06695301716559425, 0.09810654547168518, 0.00021600300905416783, 0.0809572956136677, 0.025488291152244952, -0.024586105798102182, -0.0068171982552548095, -0.016925438512887896, 0.06112790698079646, -0.023993803098271444, 0.0724521985993016, -0.02769969284849911, 0.006543008451126341, 0.0, 0.022070991129581677, 0.0, 0.03412546628025749, 0.03995629893331537, 0.06785914644513844]], [0.1973914351391281]], 101: [949, 708, 702, 0.16928161686066162, 0.1711160568145017, False, 0.03, 1, [0.019696304817549214, 0.04029291163917285, 0.00842220801316618, -0.015614424948566269, 0.020090741862580197, 0.004618093385625136, 0.02458153303724724, -0.00029875454538805767, 0.17629094947251528, 0.0014277702057385907, 0.0, 0.0240366329617325, -0.007290162357440729, 0.07051637978900611, 0.13159355913381454, -0.3020544142143254, 0.0, 0.20766935668588066, 11.031926707384786, 0.08932035785031361], [0.2731023804063745, 0.5080842462883441, 0.209583639924677, 0.19250716105278712, 0.32558753349416925, 0.04526652161134645, 0.14998496314090143, 0.13930338316539068, 1.0589319269687174, 0.30886238632577245, 0.01, 0.32792974705990025, 0.24538479090683088, 0.2560152729242117, 0.33886861969390836, 2.932488790180574, 0.01, 0.1784552966453121, 7.630765056990239, 2.0811502142329057], [[0.2068810693773133, 0.1901780442314399, 0.21668566573892542, -0.1965848447612463, 0.019983163770771053, 0.1980201660988993, 0.016930213733259074, -0.05135827608237547, -0.05048468492794196, 0.22683767598778268, 0.0, 0.2539564360725232, 0.016143647443791997, -0.056373510464069944, 0.7399014823164689, 0.01835720564903981, 0.0, -0.006505190523790262, -0.06612265470000281, -0.13251975239972646]], [0.7194809617410778]], 102: [676, 482, 480, 0.18800898532161087, 0.18771191357312406, False, 1, 0.75, [0.012752692243806402, 0.02744644359081311, 0.006516418289326173, -0.00941929528352416, 0.01350693061542041, 0.003247160152385883, 0.0017134455682425542, 0.00040869194028082275, 0.005382545174932718, -0.006100502313977393, 0.0, 0.01593571357285029, 5.417675253951983e-05, 0.023836985774702037, 0.0, 0.08073817762399077, 0.0, 0.21647786507830488, 9.270280661284122, 0.053472858257945115], [0.2778820789318307, 0.5242112050910986, 0.21383592655953698, 0.19498502836218312, 0.3466562272284358, 0.04098990878597555, 0.12945565984681612, 0.14305959843477342, 1.077883041414011, 0.3194249017215716, 0.01, 0.33043127085903096, 0.2399836249274089, 0.15254108916576456, 0.01, 3.555624067272236, 0.01, 0.1746952056642677, 6.0082281366656805, 1.6540488487407479], [[1.021787436952964, -0.0618598905873893, 0.014770208375187123, -0.10917591519750623, 0.02799482513745755, 0.32319931498115445, 0.04805332732939794, 0.08274192860663415, 0.026516320462519685, 0.42109890178726955, 0.0, 0.12280864982900594, 0.04039942668387838, 0.04118662193075161, 0.0, 0.09752205716888311, 0.0, -0.014887400636599525, 0.09451608876167221, -0.3972429901759386]], [0.3322219057124354]], 103: [1307, 916, 902, 0.2009307059450084, 0.2021695505735011, False, 'tree', 0.25, [-0.00304866687378409, -0.008676505655096891, -0.006110417302034432, -0.0016399301282610027, -0.004087056449117167, -6.514022962083385e-05, -0.005793888581880505, 0.001184889574305353, -0.006746120980436249, -0.009745999935152449, 0.0, -0.004470487173773434, -0.032440624183917875, 0.0, 0.0, 0.10658871149089273, -0.038228018889138744, 0.357217581603679, 41.230042725432874, -0.07849713295582698], [0.45643302327757557, 0.6340286196083053, 0.36800551252063235, 0.40275609282856545, 0.5594943712627707, 0.09136709656911277, 0.1697816681937785, 0.21099136107756153, 0.6645303178719211, 0.4138484906092798, 0.01, 0.4720302546030564, 0.6919897966764386, 0.01, 0.01, 1.0798434277098645, 0.48301514333505413, 0.2841408075254832, 14.860173305989388, 10.34537701688265], [[[[0, -0.3932629745269317, 1, 6], [17, 0.3065030482575809, 2, 5], [15, 0.3643225290016861, 3, 4], [-0.037604124946587804], [-0.0006856193036482056], [-0.06667398738699622], [17, 0.015130567630404945, 7, 10], [16, 1.1143087878629614, 8, 9], [0.014242142708263189], [-0.02479683742810289], [4, 0.676791521275373, 11, 12], [0.00900740777291504], [0.05988760400852088]]], [[[0, -0.3932629745269317, 1, 6], [0, -1.393812915003828, 2, 3], [-0.07489361795572493], [15, 0.3643225290016861, 4, 5], [-0.04063862262106324], [-0.01126589903389041], [17, -0.25930702296035807, 7, 10], [16, 1.1143087878629614, 8, 9], [0.011006872633274262], [-0.02553781755096412], [4, 1.0248491959045158, 11, 12], [0.030224612355518776], [0.059370557201281135]]], [[[0, -0.3932629745269317, 1, 6], [0, -1.393812915003828, 2, 3], [-0.07019502259854836], [15, 1.2903827098936542, 4, 5], [-0.03505381447608035], [0.006129838737876285], [17, -0.25930702296035807, 7, 10], [16, 1.1143087878629614, 8, 9], [0.010322528713619973], [-0.02413787144335389], [0, 1.497231917574621, 11, 12], [0.03484905244459218], [0.06556573176968043]]], [[[0, -0.3932629745269317, 1, 4], [17, 0.3065030482575809, 2, 3], [-0.023391469399616317], [-0.055355705059060484], [17, 0.015130567630404945, 5, 12], [16, 1.1143087878629614, 6, 11], [0, 0.021424381976090503, 7, 10], [1, 0.08223138557777085, 8, 9], [0.008613322556356048], [-0.025515721055161162], [0.019130351199202804], [-0.021329884632857257], [0.04703291885691897]]], [[[0, -0.42534676173280733, 1, 4], [17, 0.9925125869973479, 2, 3], [-0.028881040432730983], [-0.06273265171770906], [17, -0.25930702296035807, 5, 10], [16, 1.1143087878629614, 6, 9], [0, 0.021424381976090503, 7, 8], [-0.00024836147093700755], [0.015926893596576955], [-0.022420633628260075], [0, 1.497231917574621, 11, 12], [0.030726138837265358], [0.060351075705888546]]], [[[0, -0.4878334187230468, 1, 4], [0, -1.393812915003828, 2, 3], [-0.05917223066220894], [-0.02854438401124244], [17, -0.25930702296035807, 5, 10], [16, 1.1143087878629614, 6, 9], [0, 0.021424381976090503, 7, 8], [-0.0008678887862121902], [0.014969295959157468], [-0.021898509100263468], [4, 1.0248491959045158, 11, 12], [0.022833182841551766], [0.049155953062393974]]], [[[0, -0.3932629745269317, 1, 6], [17, 0.8226231353074412, 2, 5], [15, 0.3643225290016861, 3, 4], [-0.029448329654476316], [-0.00221275051845579], [-0.0531850362971934], [17, 0.015130567630404945, 7, 10], [16, 1.1143087878629614, 8, 9], [0.009689108376088135], [-0.018296679207541282], [4, 0.676791521275373, 11, 12], [0.0011385004527169357], [0.044596447797456376]]], [[[0, -0.49913772700710496, 1, 6], [0, -1.393812915003828, 2, 3], [-0.053027516454636776], [15, 1.2903827098936542, 4, 5], [-0.028278223357344513], [0.010319799743562971], [17, -0.25930702296035807, 7, 10], [16, 1.1143087878629614, 8, 9], [0.006215166380294484], [-0.018376924642887933], [0, 1.497231917574621, 11, 12], [0.025513640962772744], [0.053623517415731584]]], [[[0, -0.353865296472958, 1, 6], [17, 0.3065030482575809, 2, 3], [-0.015502175744017343], [5, -1.030003544210424, 4, 5], [-0.007720305888464929], [-0.047348825579631944], [17, 0.015130567630404945, 7, 10], [16, 1.1143087878629614, 8, 9], [0.00908278640740746], [-0.016257130117155176], [4, 0.676791521275373, 11, 12], [-8.512636340252968e-05], [0.04051591980819236]]], [[[0, 0.021424381976090503, 1, 10], [17, 0.3065030482575809, 2, 7], [6, -1.114184930142462, 3, 4], [-0.030067788301901304], [9, -0.3976823597510194, 5, 6], [0.0063094556542141415], [-0.015098000905734215], [5, -1.030003544210424, 8, 9], [-0.007350966104269373], [-0.04465116240750308], [11, 1.2977797115467755, 11, 12], [0.014581916817418288], [0.04480928790163348]]], [[[0, -0.4878334187230468, 1, 4], [0, -1.393812915003828, 2, 3], [-0.04611143345300113], [-0.020860161764855625], [17, -0.25930702296035807, 5, 8], [16, 1.1143087878629614, 6, 7], [0.0055568551856053075], [-0.01799345990148482], [0, 1.497231917574621, 9, 12], [18, 0.5565182252103293, 10, 11], [0.03722130209079338], [0.011411250440815689], [0.047763277214329006]]], [[[0, 0.021424381976090503, 1, 10], [17, 0.3065030482575809, 2, 9], [6, -1.114184930142462, 3, 4], [-0.02800950501140129], [9, -0.3976823597510194, 5, 8], [15, 0.3643225290016861, 6, 7], [-0.0017454321603110894], [0.027309596219205916], [-0.014051478615672101], [-0.0353259754200046], [0, 1.497231917574621, 11, 12], [0.013980460559154296], [0.04577735067040131]]], [[[0, -0.353865296472958, 1, 8], [0, -1.393812915003828, 2, 3], [-0.041966001078580326], [16, 1.1143087878629614, 4, 7], [12, 0.27476108864615933, 5, 6], [-0.019785961401122175], [0.00038343861057491354], [-0.042341456202514345], [17, -0.7631521016642994, 9, 10], [-0.0010256518333876794], [0, 1.497231917574621, 11, 12], [0.017140605752165007], [0.04388556723272505]]], [[[0, -0.49913772700710496, 1, 2], [-0.02491520772989301], [17, 0.015130567630404945, 3, 12], [8, -0.7422594060104742, 4, 5], [0.0243777998925673], [19, 0.18893084962126724, 6, 9], [1, -0.004618754335330714, 7, 8], [0.0033566412658819745], [-0.01692579461499012], [4, 0.7777689011716136, 10, 11], [0.016820553056677682], [-0.016319178627474624], [0.028868261410509147]]], [[[0, 0.021424381976090503, 1, 8], [17, 0.3065030482575809, 2, 5], [6, -1.114184930142462, 3, 4], [-0.02554922487848946], [-0.0031369681654380695], [5, -1.030003544210424, 6, 7], [-0.0010451239297216447], [-0.03548244914857369], [4, 1.1561821837472488, 9, 10], [0.010017842048778001], [7, -1.2423083156749641, 11, 12], [-0.013045814900240246], [0.038791572114768164]]], [[[0, -0.3932629745269317, 1, 4], [4, -1.8658735096369672, 2, 3], [-0.047062353391983905], [-0.016045509022297875], [4, 1.1561821837472488, 5, 10], [8, -0.7422594060104742, 6, 7], [0.025235831403834477], [19, 0.18893084962126724, 8, 9], [-0.004374518989967762], [0.010565969375009393], [7, -1.2423083156749641, 11, 12], [-0.01262677357214397], [0.03701809985758748]]], [[[0, -0.49913772700710496, 1, 6], [4, -1.8658735096369672, 2, 3], [-0.045104745081702806], [16, 1.1143087878629614, 4, 5], [-0.011839460212898915], [-0.04341800698213947], [17, -0.25930702296035807, 7, 8], [0.0019229375675539658], [3, -0.816865659937478, 9, 10], [0.03356736774659275], [2, 0.197478000234413, 11, 12], [-0.03425597982205558], [0.015019850714182133]]], [[[0, -0.49913772700710496, 1, 2], [-0.01996355786736102], [4, 1.1561821837472488, 3, 10], [8, -0.7422594060104742, 4, 5], [0.024043202343077264], [6, -1.4754592654569165, 6, 7], [-0.0252454193455808], [3, -0.27835215569116967, 8, 9], [0.011644248839126741], [-0.0029912076407953656], [7, -1.2423083156749641, 11, 12], [-0.013060059035583653], [0.034183403899264386]]], [[[0, 0.021424381976090503, 1, 6], [0, -1.393812915003828, 2, 3], [-0.03340463980662218], [16, 1.1143087878629614, 4, 5], [-0.004060329486272863], [-0.03248102234471985], [0, 1.497231917574621, 7, 12], [7, 1.8275962035367896, 8, 11], [15, -0.5617376518902819, 9, 10], [-0.008065393819308202], [0.010238875900626321], [0.040799022697578284], [0.03600607512275549]]], [[[19, 0.18893084962126724, 1, 8], [19, -1.4141486848684457, 2, 5], [5, -1.342885738488567, 3, 4], [0.016675532929466816], [-0.036739207027106036], [16, 1.1143087878629614, 6, 7], [-0.0022122665925627047], [-0.028094825273087255], [0, 1.497231917574621, 9, 12], [18, 0.3546363266465453, 10, 11], [0.026679471542705613], [0.005903903029100944], [0.03351313409986452]]], [[[0, -0.49913772700710496, 1, 2], [-0.017203384394299484], [0, 1.497231917574621, 3, 12], [8, -0.7422594060104742, 4, 5], [0.023115454020821415], [6, -1.4754592654569165, 6, 7], [-0.02335514243111886], [3, -0.27835215569116967, 8, 11], [17, 0.8385059703085528, 9, 10], [0.013870446234601387], [-0.021854962066717068], [-0.002476185931534538], [0.03318450766731908]]], [[[19, 0.18893084962126724, 1, 12], [0, -1.393812915003828, 2, 3], [-0.029558822409007837], [16, 1.1143087878629614, 4, 11], [2, -1.2056531201241052, 5, 6], [-0.01837705893856741], [1, -0.004618754335330714, 7, 10], [17, -0.4903580953640626, 8, 9], [0.013460217192759822], [-0.0033836860471101555], [-0.00913094031918429], [-0.02602240115230667], [0.014218397602900978]]], [[[0, 0.25341206200219135, 1, 6], [4, -1.8658735096369672, 2, 3], [-0.038109729009820605], [16, 1.1143087878629614, 4, 5], [-0.0029740242818958496], [-0.025994940992384342], [0, 1.497231917574621, 7, 12], [1, 0.4183992327345786, 8, 11], [7, -0.8586579733042204, 9, 10], [-0.011643592781529499], [0.030483984926246977], [0.0031033620325147384], [0.031249647005021235]]], [[[19, -0.5548497746923546, 1, 4], [5, -1.321908493440646, 2, 3], [0.013543410053630283], [-0.019503056111829165], [11, 1.2977797115467755, 5, 12], [15, -0.5617376518902819, 6, 7], [-0.0089487000074283], [8, -0.7422594060104742, 8, 9], [0.0210353145479151], [6, -1.4754592654569165, 10, 11], [-0.02166488817296582], [0.004785707274105884], [0.026301575954911994]]], [[[0, 0.3670484216690868, 1, 12], [17, 0.9925125869973479, 2, 11], [16, 1.1143087878629614, 3, 10], [6, -1.114184930142462, 4, 7], [1, -1.0721512075778372, 5, 6], [0.021887327619909323], [-0.02371666082116904], [16, -0.9560196765726305, 8, 9], [0.016307350430823566], [-0.000985312326807356], [-0.02382926397402775], [-0.026487166455880413], [0.013326613717769437]]], [[[0, -0.353865296472958, 1, 8], [4, -1.8658735096369672, 2, 3], [-0.03499893866760819], [1, -0.5478500051631836, 4, 7], [12, 0.27476108864615933, 5, 6], [-0.01165507735405383], [0.009168049298812998], [-0.02091128707521063], [0, 1.497231917574621, 9, 12], [7, 1.7722072852769144, 10, 11], [0.0025481647800864875], [0.02871131621899487], [0.028298349733411502]]], [[[19, -0.5548497746923546, 1, 8], [9, -0.3976823597510194, 2, 7], [17, 0.8226231353074412, 3, 6], [3, -0.030469624042295328, 4, 5], [-0.028473315033645242], [0.009830551947856833], [-0.02316451050794131], [-0.03495152960835429], [4, 1.1561821837472488, 9, 10], [0.0020038369538344656], [7, -1.2423083156749641, 11, 12], [-0.01688497978620992], [0.0261526788697715]]], [[[19, 0.18893084962126724, 1, 12], [4, -1.8658735096369672, 2, 3], [-0.032756005877476194], [16, 1.1143087878629614, 4, 11], [5, -0.9674033510651584, 5, 6], [0.011671742424237465], [6, -1.0505937003753494, 7, 8], [-0.02315389754670291], [16, -0.9560196765726305, 9, 10], [0.0168445710619196], [-0.0041498039099503465], [-0.022802159531202057], [0.010828340304870213]]], [[[11, 0.3364236255181511, 1, 12], [17, 0.3065030482575809, 2, 9], [6, -1.114184930142462, 3, 4], [-0.018902177612095505], [4, -0.6319493466783784, 5, 8], [3, 0.22671207676134303, 6, 7], [-0.007021276573250584], [0.028112842014692316], [-0.0021412083147305683], [5, -1.030003544210424, 10, 11], [0.007450063785587548], [-0.021939443891381766], [0.010695757113222602]]], [[[19, -0.5548497746923546, 1, 8], [9, -0.3976823597510194, 2, 7], [17, 0.8226231353074412, 3, 6], [3, -0.030469624042295328, 4, 5], [-0.026415218892673537], [0.00979516095547188], [-0.020320429385036632], [-0.033027772022802895], [0, 1.497231917574621, 9, 12], [7, 1.7722072852769144, 10, 11], [0.000893426882992723], [0.026800806405927188], [0.02533348761457876]]], [[[0, 0.021424381976090503, 1, 8], [4, -1.8658735096369672, 2, 3], [-0.03003298898302689], [16, 1.1143087878629614, 4, 7], [1, 0.08223138557777085, 5, 6], [0.0002751360389795164], [-0.020680739248177402], [-0.024156857810951088], [7, 1.8275962035367896, 9, 12], [0, 1.497231917574621, 10, 11], [0.00281439726609007], [0.02212059471384497], [0.03835469137315897]]], [[[19, -0.5548497746923546, 1, 4], [12, 0.4023146416764836, 2, 3], [-0.019351255856920328], [0.00022674961606782682], [11, 1.2977797115467755, 5, 12], [8, -0.7422594060104742, 6, 9], [2, -0.9314361680721923, 7, 8], [-0.019211574393135155], [0.02101710982239349], [3, -0.27835215569116967, 10, 11], [0.006760891477067205], [-0.0054755377136305105], [0.0199717859944322]]], [[[0, -0.353865296472958, 1, 10], [5, -0.814807764877582, 2, 3], [0.007047772235538863], [4, -1.697504290806961, 4, 5], [-0.03389054410042795], [9, -0.3976823597510194, 6, 9], [12, 0.46871581467119594, 7, 8], [-0.00904015306069776], [0.011512842850408494], [-0.027226468030942745], [7, 1.8275962035367896, 11, 12], [0.003268141774271606], [0.029543886537101195]]], [[[0, 0.3670484216690868, 1, 12], [16, 1.1143087878629614, 2, 9], [4, -1.8658735096369672, 3, 4], [-0.02742187406693662], [5, -1.0437436355086378, 5, 6], [0.01300682214676811], [6, -1.0505937003753494, 7, 8], [-0.020593891800394136], [0.0004905924563204248], [6, 0.6623183621089462, 10, 11], [-0.02998228750748125], [0.008412951041480867], [0.008959399585376782]]], [[[19, -0.5548497746923546, 1, 2], [-0.010469829483114186], [7, 1.7722072852769144, 3, 12], [3, 0.030088722684673684, 4, 5], [0.006351787140132119], [7, 0.5642104699013681, 6, 11], [2, -0.3245063405377506, 7, 8], [-0.02613555761249654], [11, -0.02378974404330883, 9, 10], [0.01506230700185917], [-0.005985798882963575], [-0.020854110808724204], [0.026698283614808725]]], [[[19, 0.18893084962126724, 1, 12], [16, -0.9560196765726305, 2, 7], [19, -0.030785242619726115, 3, 6], [9, -0.4400778727583876, 4, 5], [0.01419145680155362], [-0.02295551698275173], [0.028592157571748867], [4, -1.664799916028754, 8, 9], [-0.026834432294613828], [7, -1.8485940693661786, 10, 11], [0.020013296503950978], [-0.005920130225273823], [0.007625146042748983]]], [[[4, 0.6607628340143163, 1, 4], [17, 0.3065030482575809, 2, 3], [1.3227780483105807e-05], [-0.013583260093755036], [3, -0.8295537092542049, 5, 12], [6, -0.18036477991519095, 6, 11], [5, -0.4597506972421344, 7, 8], [-0.028720100276961938], [7, 1.0135888153750388, 9, 10], [0.0253090497116889], [-0.021455031196309083], [0.034207771944382036], [0.00010199471720832853]]], [[[4, 1.1561821837472488, 1, 10], [15, 1.2903827098936542, 2, 9], [1, -1.6948694656600103, 3, 6], [6, -0.6241852747099272, 4, 5], [0.006499917814951881], [-0.0351560185347229], [7, 1.8915906948256458, 7, 8], [-0.002994678794145764], [0.02021525122382276], [0.015761116369089827], [7, -1.2423083156749641, 11, 12], [-0.019587990059236816], [0.02003455599268]]], [[[16, 1.1143087878629614, 1, 10], [4, 1.0914069492586749, 2, 7], [4, -1.8658735096369672, 3, 4], [-0.024175669033307305], [2, -1.2213837290831047, 5, 6], [-0.012231318903225263], [0.002449511412466974], [7, -1.2423083156749641, 8, 9], [-0.019189026235499482], [0.021660727135468558], [5, 1.397278799837148, 11, 12], [-0.01962846410680806], [0.022162062810811425]]], [[[19, -0.5548497746923546, 1, 6], [9, -0.3976823597510194, 2, 3], [-0.003667691436357961], [5, 0.681603977554291, 4, 5], [-0.03748928563987627], [0.012166051190259802], [7, 1.7722072852769144, 7, 12], [15, 1.2903827098936542, 8, 11], [3, 0.030088722684673684, 9, 10], [0.004344051643849623], [-0.006608957908363749], [0.019712111416706056], [0.02453862729466715]]], [[[0, 1.497231917574621, 1, 12], [17, 0.8385059703085528, 2, 11], [16, 1.1143087878629614, 3, 10], [4, 1.0914069492586749, 4, 9], [2, -1.2056531201241052, 5, 6], [-0.014398235398395895], [8, -0.7422594060104742, 7, 8], [0.019181794812765253], [0.0007799652623146039], [0.022702411268934953], [-0.015476114182123857], [-0.015934217339661216], [0.019029516209530913]]], [[[7, 1.7722072852769144, 1, 12], [15, 1.2903827098936542, 2, 11], [19, -0.2341808912144083, 3, 6], [12, -1.9432903981727108, 4, 5], [0.025549231516327212], [-0.009691260319461166], [6, 1.1869201982174804, 7, 10], [6, 0.5394922588891213, 8, 9], [0.002184540429712986], [-0.013542820489659038], [0.013758968079223883], [0.016028360504795947], [0.02077133211734002]]], [[[0, 1.497231917574621, 1, 12], [17, 0.8385059703085528, 2, 11], [16, 1.1143087878629614, 3, 10], [6, -1.114184930142462, 4, 7], [1, -1.0407921901507204, 5, 6], [0.022958902251970538], [-0.014551964866986065], [0, 1.1416655441018357, 8, 9], [0.0033547430203564993], [0.030621877944609726], [-0.014535206433790167], [-0.014798787364884733], [0.018056583281796816]]], [[[7, 1.7722072852769144, 1, 12], [15, 1.2903827098936542, 2, 11], [3, 1.8538651681536744, 3, 10], [6, 1.2723901753165112, 4, 7], [5, -1.0437436355086378, 5, 6], [0.00798874779900455], [-0.0046518096355642035], [1, -1.3595795965110882, 8, 9], [-0.023716246266261187], [0.015044771439729465], [-0.022050062109226165], [0.015145503919875696], [0.01976166278338016]]], [[[9, -2.0028828328435857, 1, 2], [-0.024190886706597605], [15, 1.2903827098936542, 3, 8], [7, 1.8915906948256458, 4, 7], [6, -2.2685226904729268, 5, 6], [-0.02896965039772329], [-0.0007490507817345367], [0.02164880611351426], [17, -1.0200965722251911, 9, 10], [-0.014321075006994574], [12, 0.8969594121189983, 11, 12], [0.03135372904554517], [-0.006913299838884383]]], [[[0, 1.497231917574621, 1, 12], [17, 0.8385059703085528, 2, 11], [16, 1.1143087878629614, 3, 10], [4, 1.0914069492586749, 4, 9], [3, 0.4932518700906497, 5, 8], [2, 0.5863632220383399, 6, 7], [0.001582292005789247], [-0.02371258171046759], [0.008984578547094977], [0.021060897369386582], [-0.013639897417651214], [-0.01364704786310184], [0.01711223142973882]]], [[[19, 0.29398639868946796, 1, 2], [-0.0027448946785437385], [18, 0.15275442808276135, 3, 4], [0.023404719747708552], [3, -0.8295537092542049, 5, 8], [7, 1.0135888153750388, 6, 7], [0.021824093747028348], [-0.017101535799991463], [7, 0.8541320421753168, 9, 12], [12, -0.11927224330666915, 10, 11], [-0.026252630389314316], [-0.0019047563554671465], [0.015027520354917152]]], [[[4, -1.8658735096369672, 1, 2], [-0.020244217537672752], [16, 1.1143087878629614, 3, 4], [0.0021885655908400518], [5, 1.397278799837148, 5, 12], [18, -0.5874791999844465, 6, 7], [0.005170033881171633], [7, 0.771297571749388, 8, 11], [3, -0.912061196017155, 9, 10], [0.007334424632402123], [-0.039025448723060185], [0.004468594656644653], [0.022821474867847236]]], [[[9, -2.0028828328435857, 1, 2], [-0.022448642293706734], [15, 1.2903827098936542, 3, 8], [7, 1.8915906948256458, 4, 7], [6, -2.2685226904729268, 5, 6], [-0.027875654947047367], [-0.000721322613990133], [0.020524451648461322], [17, -1.0200965722251911, 9, 10], [-0.013911652154396024], [12, 0.8969594121189983, 11, 12], [0.029799830499406356], [-0.006776568567930608]]], [[[11, 1.2977797115467755, 1, 10], [17, 0.8226231353074412, 2, 9], [6, 1.1869201982174804, 3, 8], [15, -0.5617376518902819, 4, 5], [-0.010658785968372364], [6, -1.114184930142462, 6, 7], [-0.010813719029584619], [0.003052410758065364], [0.012649127737076988], [-0.013332156386906996], [12, 1.5625061430211769, 11, 12], [0.01776541184904579], [-0.02025218940301196]]], [[[5, -1.3975091797216659, 1, 2], [0.011884849430733301], [4, -1.697504290806961, 3, 4], [-0.020761247953625675], [3, -1.330070904459309, 5, 8], [12, 1.0326663940049443, 6, 7], [0.020382489079843486], [-0.014435229148389657], [18, -0.5201852337965186, 9, 12], [18, -1.1258309294878703, 10, 11], [-0.001213078793776018], [0.025723115231105445], [-0.004157032444490938]]], [[[7, 1.7722072852769144, 1, 12], [5, -1.0437436355086378, 2, 5], [3, 0.6188045431111884, 3, 4], [0.0009990723928292955], [0.022422337811679623], [0, -1.8601402547039614, 6, 7], [-0.026768610958982263], [6, 1.2723901753165112, 8, 9], [-0.0029726119982948726], [19, -1.4141486848684457, 10, 11], [-0.02043457547590086], [0.014593777611568043], [0.01697829178823731]]], [[[3, 1.8538651681536744, 1, 10], [0, 1.497231917574621, 2, 9], [6, -2.2685226904729268, 3, 4], [-0.022025711844253663], [19, 1.4442898229666854, 5, 8], [15, -0.5617376518902819, 6, 7], [-0.006917479608474571], [0.0027321954898743566], [-0.019221722088253658], [0.01477844293517879], [6, 0.6224120791163048, 11, 12], [-0.02873944316648207], [0.009743243975555555]]], [[[7, 1.7722072852769144, 1, 10], [15, 1.2903827098936542, 2, 3], [-0.0018393077166655553], [17, -1.0200965722251911, 4, 5], [-0.012455430121326194], [17, 0.7004651258364027, 6, 9], [12, 0.8609214665216952, 7, 8], [0.033412425918282154], [-0.004442838351054842], [-0.008700392634870612], [11, -0.1636300540897822, 11, 12], [-0.006018760187544949], [0.027227633953017753]]], [[[3, 1.8538651681536744, 1, 10], [0, 1.497231917574621, 2, 9], [18, -0.5874791999844465, 3, 8], [18, -2.2698283546826463, 4, 5], [-0.011309759640569954], [9, -1.2531431745319672, 6, 7], [-0.022219979258812285], [0.01629213322192755], [-0.0020082669906484707], [0.014124931461051765], [6, 0.6224120791163048, 11, 12], [-0.027574133062258078], [0.009475191906445713]]], [[[5, -1.3975091797216659, 1, 2], [0.010748781513593673], [7, -0.8691093250012187, 3, 12], [5, -0.3303725069269289, 4, 7], [17, 0.5204315198716685, 5, 6], [0.015694261904680425], [-0.020725056851832766], [5, 1.2265223483488432, 8, 11], [7, -1.8997032530572586, 9, 10], [0.006045849268864571], [-0.02726926199633656], [0.008628803155959828], [0.0008526634203839747]]], [[[16, 1.1143087878629614, 1, 10], [18, -2.2698283546826463, 2, 3], [-0.013495879746948332], [18, -0.6547731661723746, 4, 7], [9, -1.2531431745319672, 5, 6], [-0.015651822926140733], [0.01571628135256058], [5, -1.342885738488567, 8, 9], [0.013815292552966481], [-0.0015918892611942496], [5, 1.397278799837148, 11, 12], [-0.014546022636589604], [0.022813856486260057]]], [[[19, 0.29398639868946796, 1, 2], [-0.002268397172448705], [18, 0.15275442808276135, 3, 4], [0.020799748914413715], [1, 0.4183992327345786, 5, 10], [7, -0.8586579733042204, 6, 7], [-0.015477027092706996], [17, -0.7473238243834794, 8, 9], [-0.006358925228648893], [0.03281670154039861], [11, 1.388159303455291, 11, 12], [-0.011078477453381558], [0.013612206677181434]]], [[[9, -2.0028828328435857, 1, 2], [-0.019313026539967342], [15, 1.2903827098936542, 3, 8], [7, 1.8915906948256458, 4, 7], [6, -2.2685226904729268, 5, 6], [-0.025726274787041724], [-0.0006176805282496659], [0.017998676731810406], [17, -0.9891283624964445, 9, 10], [-0.011964147929389256], [12, 0.58735460718325, 11, 12], [0.029773982283052097], [-0.0041942952935750686]]], [[[3, 1.8538651681536744, 1, 10], [2, -1.176063561845519, 2, 3], [-0.007834953546304145], [8, -0.7422594060104742, 4, 5], [0.01375463609814565], [3, -1.35890935738337, 6, 9], [6, -0.5563988873621714, 7, 8], [-0.02112019462380039], [0.032211118318999234], [-0.001105124698869619], [6, 0.6224120791163048, 11, 12], [-0.02619783208829354], [0.009332795394188399]]]], [0.23083745442299167]], 104: [354, 233, 240, 0.2108349891046327, 0.2047206529943017, False, 'tree', 0.5, [0.011104847384592597, 0.010735329880240433, 0.011817927318193922, 0.00048244722422071925, 0.0123643357548886, 0.0008174143321959208, -0.0004418072798661112, 0.003325186447429391, -0.04106776180698152, -0.004770877272853716, 0.0, 0.011335480093973218, 0.10425711654332913, 0.0, 0.0, 0.1971252566735113, -0.009240246406570842, 0.3409152205521248, 33.983572895277206, 0.17489280364047727], [0.43054807355910474, 0.6222569776997595, 0.33250224314313354, 0.31919932829785796, 0.5413030512329459, 0.07468189565127095, 0.13476588349640184, 0.19058495594031835, 1.0154642526380508, 0.42902044731222577, 0.01, 0.4529639472471389, 0.4585190951407755, 0.01, 0.01, 1.671770677414562, 0.1946851240280158, 0.2631953146938363, 16.9410663817314, 8.901197752991814], [[[[4, -0.00021050150544067974, 1, 8], [11, -0.5311194091797098, 2, 3], [-0.05836328210052572], [9, -0.4310889727860449, 4, 5], [0.012097804691034634], [11, 0.03442350029124147, 6, 7], [-0.036718009407266404], [0.008904963647188943], [0, 0.5772615770085752, 9, 12], [0, 0.07081096829264369, 10, 11], [0.03478804110912946], [-0.004175391566827862], [0.061564722542751846]]], [[[4, -0.026028191073988904, 1, 6], [17, -0.42632124844230734, 2, 3], [-0.012938214440344492], [6, 1.1342668352756327, 4, 5], [-0.061058368996007154], [0.0012949449920527086], [0, 0.5772615770085752, 7, 12], [7, -0.17872092078585483, 8, 9], [0.025822644637908246], [19, 0.08655998842899722, 10, 11], [0.01231760982604351], [-0.030373996834588395], [0.05838565736177083]]], [[[4, -0.00021050150544067974, 1, 6], [17, 0.36018443782902065, 2, 5], [6, -0.3463593080682072, 3, 4], [-0.03586314891464744], [-0.0038385336359396545], [-0.06307012868913627], [0, 0.5772615770085752, 7, 12], [0, 0.07081096829264369, 8, 9], [0.03281198425949342], [7, -0.09705986742634291, 10, 11], [0.014570507188994154], [-0.021292312177902183], [0.05544440363126216]]], [[[4, -0.00021050150544067974, 1, 6], [17, 0.36018443782902065, 2, 5], [6, -0.3463593080682072, 3, 4], [-0.03401632202342271], [-0.0036296118273125722], [-0.05982527820714149], [0, 0.5772615770085752, 7, 12], [0, 0.07081096829264369, 8, 9], [0.03161817291448292], [2, 0.0962550960410925, 10, 11], [-0.02421979887385613], [0.011748529004381609], [0.052710078054954985]]], [[[11, 0.2157509886898274, 1, 8], [11, -0.5311194091797098, 2, 3], [-0.04783743925084646], [18, -0.6778541938576342, 4, 5], [-0.02901734026804603], [9, -0.2682419860849013, 6, 7], [0.029096705609151112], [-0.008943861674060864], [17, -0.2637326565838057, 9, 12], [4, 0.22768919199185567, 10, 11], [0.03472393540043298], [-0.008100968962619227], [0.0507664629953191]]], [[[4, -0.026028191073988904, 1, 6], [17, 0.36018443782902065, 2, 5], [6, -0.3463593080682072, 3, 4], [-0.03194795349311636], [-0.002715985068226317], [-0.054495192265576295], [0, 0.5772615770085752, 7, 12], [2, 0.0962550960410925, 8, 9], [-0.009699484888505798], [9, 0.6284758092713426, 10, 11], [0.032681796548870504], [-0.016215884068514538], [0.04778421974968941]]], [[[11, 0.2157509886898274, 1, 12], [11, -0.5311194091797098, 2, 3], [-0.04323664765638499], [9, -0.2407665705653644, 4, 9], [18, -1.2091076461022494, 5, 6], [-0.021781321520995628], [12, 0.10945248849991314, 7, 8], [0.04441391463687368], [-0.0073000100040532525], [9, 0.08488043425595435, 10, 11], [-0.0381770713554227], [0.004547998891381142], [0.0361210610256325]]], [[[4, 0.06812359528332221, 1, 6], [11, 0.03442350029124147, 2, 5], [6, 1.498266374586966, 3, 4], [-0.03538318014774367], [0.01040082993700806], [0.01487563619157398], [17, -0.2637326565838057, 7, 10], [0, 0.07081096829264369, 8, 9], [0.035588555092016916], [-0.006070663762945572], [9, 0.18678782594543694, 11, 12], [-0.006815402781528756], [0.04907042765753092]]], [[[4, -0.026028191073988904, 1, 8], [17, 0.36018443782902065, 2, 7], [6, -0.3463593080682072, 3, 4], [-0.02813821297529821], [9, -0.2407665705653644, 5, 6], [0.013618154977902055], [-0.017381502700696716], [-0.048332970385945036], [11, 0.8463903453328296, 9, 12], [7, -0.2048731595742622, 10, 11], [0.02661523080088748], [-0.004310355909611282], [0.04648924816917177]]], [[[11, 0.2157509886898274, 1, 10], [17, -0.42632124844230734, 2, 7], [18, -0.6778541938576342, 3, 4], [-0.02456502432074254], [7, -0.7720909356892697, 5, 6], [0.03228551680341409], [-0.004663337700802131], [6, 1.1342668352756327, 8, 9], [-0.04292163990314749], [0.006643154917033733], [11, 0.8567880308024913, 11, 12], [0.013764280244510945], [0.04477069082797878]]], [[[4, -0.026028191073988904, 1, 10], [4, -0.9151849946946773, 2, 3], [-0.04277742107150471], [7, -0.9634463856747114, 4, 7], [6, -0.2337207993811769, 5, 6], [-0.015818997287297566], [0.03186286078495675], [7, 0.09094717048037973, 8, 9], [-0.03487501269031068], [0.0036448183113132427], [1, 0.7702407843255243, 11, 12], [0.009323922299963308], [0.042273357297493146]]], [[[11, 0.2157509886898274, 1, 10], [17, 0.36018443782902065, 2, 9], [2, 0.34542515716558037, 3, 8], [6, -0.3463593080682072, 4, 5], [-0.02925641486009213], [2, -0.254565502674182, 6, 7], [0.016049086701707783], [-0.027147000799130946], [0.01574172800207141], [-0.042702907670963165], [4, 1.343642815935322, 11, 12], [0.01702201971444627], [0.05048923149150428]]], [[[4, 0.06812359528332221, 1, 6], [11, 0.03442350029124147, 2, 5], [7, 0.08452556002232264, 3, 4], [-0.03582582290395384], [-0.00956810340436924], [0.014345197779510883], [17, -0.2637326565838057, 7, 10], [0, -0.007235281447851013, 8, 9], [0.03670305468079909], [-0.006773459467931499], [9, 0.18678782594543694, 11, 12], [-0.008147084958727662], [0.04078886690516894]]], [[[4, -0.026028191073988904, 1, 8], [17, 0.36018443782902065, 2, 7], [9, -0.4310889727860449, 3, 4], [0.005890887346413218], [7, -0.9634463856747114, 5, 6], [0.012848848464023134], [-0.03137405356728439], [-0.03976701472621207], [4, 1.343642815935322, 9, 12], [7, -0.09705986742634291, 10, 11], [0.0243857611216667], [-0.0006387099914365542], [0.04763767909618015]]], [[[11, 0.2157509886898274, 1, 12], [4, -0.9151849946946773, 2, 3], [-0.03674523706770374], [7, -0.9497297416634607, 4, 7], [6, -0.13889439398185782, 5, 6], [-0.009896766996847368], [0.03553053788248875], [7, 0.1773578762281085, 8, 9], [-0.02531067571327168], [7, 0.46997956788034895, 10, 11], [0.027646969027087787], [-0.009457599859008951], [0.025426208914147767]]], [[[0, -0.37268059477874843, 1, 6], [5, 1.354589756299143, 2, 5], [18, 0.5027090333526221, 3, 4], [-0.012474894323042312], [-0.04691335569380888], [0.00558414571210026], [17, -0.2637326565838057, 7, 12], [9, -0.2407665705653644, 8, 11], [18, -1.2681358074627624, 9, 10], [-0.016657903869288542], [0.035744844961502216], [-0.007300565486591583], [0.03248305102576493]]], [[[4, 0.06812359528332221, 1, 10], [11, 0.03442350029124147, 2, 9], [7, 0.08452556002232264, 3, 6], [6, 0.6924704178844296, 4, 5], [-0.03980773523721966], [0.0072418113242550455], [12, 0.22888938298169334, 7, 8], [0.008047982986290616], [-0.02495261668133232], [0.01370262789274651], [4, 1.343642815935322, 11, 12], [0.011215689584305402], [0.04437692763848228]]], [[[0, -0.37268059477874843, 1, 6], [5, 1.354589756299143, 2, 5], [18, 0.5027090333526221, 3, 4], [-0.010937281449473493], [-0.044118059676639725], [0.006072970777626068], [17, 0.2009666971667592, 7, 12], [18, -1.386192130183788, 8, 9], [-0.01650487353726653], [9, -0.27706544369998043, 10, 11], [0.0320147620505606], [0.0011974279336962248], [0.03409803195813956]]], [[[11, 0.2157509886898274, 1, 10], [2, 0.34542515716558037, 2, 9], [3, 0.5077236905790827, 3, 8], [11, -0.10139470760482315, 4, 7], [12, 0.10518356828152918, 5, 6], [0.02266849161891611], [-0.016415077864871352], [-0.029105562560518456], [-0.03242211871698208], [0.012745445669951819], [4, 1.343642815935322, 11, 12], [0.011387361048735011], [0.042034723602916116]]], [[[11, -0.5311194091797098, 1, 4], [5, 1.354589756299143, 2, 3], [-0.03061020245958472], [0.005452599603642757], [17, -0.2637326565838057, 5, 12], [9, -0.2407665705653644, 6, 11], [18, -1.2091076461022494, 7, 8], [-0.015703999785463107], [12, 0.10945248849991314, 9, 10], [0.040239189285544326], [-0.005156453476512674], [-0.007985379143278662], [0.028917012376960503]]], [[[4, -0.026028191073988904, 1, 8], [17, 0.36018443782902065, 2, 7], [9, -0.4310889727860449, 3, 4], [0.008729498232513098], [7, -0.9634463856747114, 5, 6], [0.013028402979844466], [-0.026943350080526732], [-0.03178259536538495], [4, 1.343642815935322, 9, 12], [7, -0.09705986742634291, 10, 11], [0.020767686221284505], [-0.004007825753436453], [0.03993274923032231]]], [[[0, -0.37268059477874843, 1, 6], [5, 1.354589756299143, 2, 5], [18, 0.5027090333526221, 3, 4], [-0.007880214700710483], [-0.03991256569121804], [0.006596972207578344], [4, 1.343642815935322, 7, 12], [6, 0.9246136246956902, 8, 11], [12, -0.5971504589402438, 9, 10], [0.017482980128194846], [-0.007332692013807038], [0.023923198046499197], [0.038763191963914624]]], [[[11, -0.5311194091797098, 1, 2], [-0.022141992464338144], [17, -0.2637326565838057, 3, 12], [9, -0.2407665705653644, 4, 9], [18, -1.2091076461022494, 5, 6], [-0.01522309367599029], [12, 0.10945248849991314, 7, 8], [0.03850001261421896], [-0.004710080783352075], [1, -0.16155223046303444, 10, 11], [-0.029200090496953268], [-0.0001485352674782056], [0.02624815548432557]]], [[[11, 0.2157509886898274, 1, 10], [2, 0.34542515716558037, 2, 9], [3, 0.5077236905790827, 3, 6], [11, -0.10139470760482315, 4, 5], [0.00597878085448585], [-0.027447610719133722], [7, 1.0307131784035508, 7, 8], [-0.03494376307315418], [0.0157840800912664], [0.01253273696170657], [7, -0.07496820619497124, 11, 12], [0.029805937545414874], [0.004232446354774435]]], [[[19, -0.4738702572602891, 1, 2], [-0.022339309556001188], [4, 1.343642815935322, 3, 12], [6, -0.3463593080682072, 4, 9], [2, -0.19035790040489337, 5, 6], [-0.029893316095966477], [6, -0.7082117749691942, 7, 8], [0.02246931004982353], [-0.01379316899319289], [2, -0.20538036050764116, 10, 11], [0.026635090060033624], [0.0006028460652274164], [0.03638860737010189]]], [[[0, 0.5772615770085752, 1, 12], [17, 0.36018443782902065, 2, 11], [6, -0.3463593080682072, 3, 8], [12, 0.004296961065871933, 4, 7], [3, -0.22156188109533292, 5, 6], [-0.021950598355993212], [0.017509689862871138], [-0.03080465850227766], [2, -0.254565502674182, 9, 10], [0.020772759955858113], [-0.002401844671777437], [-0.027107228116659367], [0.022351444719920878]]], [[[11, 0.03442350029124147, 1, 10], [4, 0.12109915300106536, 2, 9], [7, 0.08452556002232264, 3, 6], [6, 0.6924704178844296, 4, 5], [-0.03352951297505767], [0.009633805203388957], [12, 0.22888938298169334, 7, 8], [0.011365792231653906], [-0.018724919005958494], [0.01907131293405747], [7, -0.09705986742634291, 11, 12], [0.025277387380452904], [0.0011040899774395056]]], [[[1, 0.7702407843255243, 1, 12], [4, -0.9151849946946773, 2, 3], [-0.02405460443192567], [17, 0.5085186195688235, 4, 11], [12, -0.038854163983782206, 5, 8], [18, -1.2681358074627624, 6, 7], [-0.013854938546010857], [0.013309921867749288], [6, -0.3463593080682072, 9, 10], [-0.02830800301595591], [0.0023601774690816635], [0.026581685668374273], [0.024026609913721204]]], [[[4, 1.343642815935322, 1, 12], [4, -0.9151849946946773, 2, 3], [-0.02297859722907504], [7, -0.9097713592221601, 4, 7], [18, -0.6778541938576342, 5, 6], [-0.008484396028699425], [0.0258073471562348], [12, 1.0418266953792594, 8, 11], [2, 0.14158566433854466, 9, 10], [-0.0072691798264357494], [0.011357002145210161], [-0.021179022847810054], [0.033677373935939295]]], [[[4, 1.343642815935322, 1, 12], [4, -0.9151849946946773, 2, 3], [-0.021950102893858715], [7, -0.9097713592221601, 4, 7], [18, -0.6778541938576342, 5, 6], [-0.008226945324419442], [0.024742244477131452], [12, 1.0418266953792594, 8, 11], [2, 0.14158566433854466, 9, 10], [-0.006857381217703706], [0.010759030722627207], [-0.020318884169757905], [0.03272322143118894]]], [[[1, 0.7702407843255243, 1, 12], [4, -0.9151849946946773, 2, 3], [-0.02096676739795752], [17, 0.5085186195688235, 4, 11], [4, 0.7018555936160238, 5, 10], [2, 0.41805925123766385, 6, 7], [-0.005834992201083844], [12, 0.8414005795608441, 8, 9], [0.02640862277953354], [-0.017284167951892915], [-0.02404653811534295], [0.025489943306091577], [0.021674693252701983]]], [[[4, 1.343642815935322, 1, 12], [6, 0.9246136246956902, 2, 9], [17, 0.4135794077790083, 3, 6], [12, -0.5971504589402438, 4, 5], [0.010598026946055517], [-0.006901758914102546], [7, 0.979710161698301, 7, 8], [-0.03022615140377599], [0.009209773324588638], [7, -0.24146642135826463, 10, 11], [0.02954934469123419], [-0.0021817351132583447], [0.031210067112589994]]], [[[4, 1.343642815935322, 1, 12], [19, -0.4738702572602891, 2, 7], [5, 1.3708691987925263, 3, 6], [18, 0.5027090333526221, 4, 5], [-8.108793792831985e-05], [-0.034248878752928924], [0.009849007812210668], [6, 0.9246136246956902, 8, 11], [6, 0.3438324193642819, 9, 10], [0.003294028386872123], [-0.016390139683768803], [0.018217913502916596], [0.03033398848503003]]], [[[4, 1.343642815935322, 1, 12], [6, 0.9246136246956902, 2, 9], [4, -0.847799174229711, 3, 4], [-0.022544148200839605], [7, -1.4507709823427761, 5, 6], [0.02051343826977643], [7, 1.1641322908800802, 7, 8], [-0.008240095636375885], [0.01567765131406367], [7, -0.24146642135826463, 10, 11], [0.02813593171568304], [-0.002513775146643568], [0.02948492726857492]]], [[[0, 0.5772615770085752, 1, 8], [2, 0.7763052489592172, 2, 7], [17, 0.36018443782902065, 3, 6], [9, -0.4361164848969017, 4, 5], [0.010301041200318349], [-0.010233657597166056], [-0.021232970520284587], [0.015918440174107044], [8, 1.5175992240036784, 9, 12], [9, 0.7196213800927531, 10, 11], [-0.00405209172712004], [0.02957924895891068], [-0.012156329247803061]]], [[[4, 1.343642815935322, 1, 12], [6, 0.9246136246956902, 2, 11], [6, 0.17852381430550857, 3, 10], [6, -0.3463593080682072, 4, 9], [7, 1.084791730622236, 5, 8], [12, -0.5971504589402438, 6, 7], [0.011950091449117286], [-0.02934488502116049], [0.01961767890734029], [0.015383614088465582], [-0.017912449789230615], [0.013454417488146388], [0.027985217752249374]]], [[[19, -0.4738702572602891, 1, 6], [5, 1.3708691987925263, 2, 5], [18, 0.5027090333526221, 3, 4], [0.001153513223282225], [-0.032049257586907576], [0.010037543542422239], [4, 1.343642815935322, 7, 12], [6, -0.3860590305426016, 8, 11], [2, -0.19035790040489337, 9, 10], [-0.024814088848016013], [0.006753934147598885], [0.008416437086718086], [0.027207085313786947]]], [[[19, -0.4738702572602891, 1, 6], [5, 1.3708691987925263, 2, 5], [18, 0.5027090333526221, 3, 4], [0.0011085930534520721], [-0.030808863007551188], [0.009695485962897196], [4, 1.343642815935322, 7, 12], [6, -0.3860590305426016, 8, 11], [2, -0.19035790040489337, 9, 10], [-0.02375363832848265], [0.006427993372274251], [0.007930360806979442], [0.02645204329594153]]], [[[4, 1.343642815935322, 1, 12], [6, 0.9246136246956902, 2, 11], [6, 0.17852381430550857, 3, 8], [6, -0.3463593080682072, 4, 7], [7, 1.084791730622236, 5, 6], [-0.016112072382602406], [0.01966213940847299], [0.01447497850765472], [3, -0.49498492287149476, 9, 10], [0.010864682451193283], [-0.02664923396221308], [0.012498714269443363], [0.02571923823061921]]], [[[19, -0.4738702572602891, 1, 4], [5, 1.3708691987925263, 2, 3], [-0.02004444990625265], [0.009555269101055591], [18, -0.6778541938576342, 5, 8], [7, -0.35500121161523135, 6, 7], [-0.022112164273248264], [0.00587545276971276], [7, -0.3064937232044516, 9, 10], [0.023451974570090097], [12, 0.2502545768447467, 11, 12], [0.011343240999920321], [-0.013637925595779447]]], [[[4, 1.343642815935322, 1, 12], [17, 0.36018443782902065, 2, 11], [9, -0.4310889727860449, 3, 4], [0.013737976278668892], [7, -1.4507709823427761, 5, 6], [0.023091368448311472], [11, 0.2157509886898274, 7, 8], [-0.017189600583404612], [6, 0.9421834562900813, 9, 10], [-0.003286174918187062], [0.025890057883597956], [-0.01403856469904086], [0.0247431418743959]]], [[[4, 1.343642815935322, 1, 12], [6, 0.9246136246956902, 2, 11], [6, 0.17852381430550857, 3, 8], [6, -0.3463593080682072, 4, 7], [7, 1.084791730622236, 5, 6], [-0.014994727173876446], [0.01915811142551487], [0.013933458557739949], [17, -0.3895335583461453, 9, 10], [0.0023783085402489545], [-0.031459832117529396], [0.011715968711824572], [0.024060144426773376]]], [[[9, 1.4124059765387806, 1, 12], [17, 0.36018443782902065, 2, 11], [12, 1.0418266953792594, 3, 10], [9, -0.4310889727860449, 4, 7], [18, -1.2091076461022494, 5, 6], [-0.010471750069858628], [0.026372735759195277], [9, -0.08394355424349655, 8, 9], [-0.017869470935642114], [0.006392694322892416], [-0.017676828019503134], [-0.013250248801664241], [0.02356803059003871]]], [[[0, 0.5772615770085752, 1, 6], [2, 0.7763052489592172, 2, 5], [3, 0.5026634581332561, 3, 4], [-0.0010170809565204714], [-0.014806965694002742], [0.014798595469945013], [5, -0.6522502857818908, 7, 8], [0.027428743128951827], [5, -0.37609332433634723, 9, 10], [-0.02457126259639734], [1, 0.7125976585587239, 11, 12], [-0.011434275546231998], [0.022107606065675797]]], [[[4, 1.343642815935322, 1, 12], [6, 0.9246136246956902, 2, 11], [6, 0.17852381430550857, 3, 8], [6, -0.3463593080682072, 4, 7], [7, 1.084791730622236, 5, 6], [-0.014127959455930332], [0.018464840714181797], [0.013288774220678113], [3, -0.49498492287149476, 9, 10], [0.010494888070670831], [-0.02413456747116109], [0.011053808589630346], [0.022738071870107623]]], [[[19, -0.4923826629492134, 1, 6], [5, 1.3708691987925263, 2, 5], [18, 0.5027090333526221, 3, 4], [0.0037629559839079756], [-0.028766808991654416], [0.010116189007515817], [18, -0.6778541938576342, 7, 12], [3, -0.54319328788987, 8, 9], [0.01711947275154221], [2, 0.4386820280529712, 10, 11], [-0.018770759705155727], [0.013375158414211559], [0.010270856096068214]]], [[[4, 1.343642815935322, 1, 12], [17, 0.36018443782902065, 2, 11], [9, -0.4310889727860449, 3, 4], [0.013086976256630956], [7, -1.4507709823427761, 5, 6], [0.022466876784297145], [11, 0.2157509886898274, 7, 10], [4, 0.10676774266600021, 8, 9], [-0.02262635884414535], [0.004508140175789913], [0.005352228932457389], [-0.012117163622219443], [0.021802405349510813]]], [[[9, 1.4124059765387806, 1, 12], [17, 0.36018443782902065, 2, 11], [12, 1.0418266953792594, 3, 8], [9, -0.2407665705653644, 4, 5], [0.015929176815768196], [9, -0.08394355424349655, 6, 7], [-0.031061910473231966], [0.0059525765848009934], [17, -0.7545485842982776, 9, 10], [0.009944127409087984], [-0.029650761473080583], [-0.011932358873634752], [0.02147357691312367]]], [[[4, 1.343642815935322, 1, 12], [6, 0.9246136246956902, 2, 9], [6, 0.17852381430550857, 3, 6], [6, -0.3463593080682072, 4, 5], [-0.006513553138106925], [0.012771285912377842], [17, -0.3895335583461453, 7, 8], [0.002684511526481858], [-0.029053666310419207], [7, -0.24146642135826463, 10, 11], [0.024807297906477257], [-0.004668646031212293], [0.02105470474239465]]], [[[9, 1.4124059765387806, 1, 12], [6, 1.498266374586966, 2, 11], [19, -0.6494156129973525, 3, 4], [-0.016552095539934183], [2, 1.1396055935596872, 5, 10], [18, -0.5597978711366086, 6, 9], [7, -0.35500121161523135, 7, 8], [-0.023782481960913968], [0.004834353646118371], [0.012654507486888462], [-0.022113504581831454], [0.015890262608821037], [0.020578692705407485]]], [[[4, 1.343642815935322, 1, 12], [6, 0.9246136246956902, 2, 9], [7, 1.1641322908800802, 3, 8], [12, -0.5923521540648091, 4, 5], [0.007474277545454128], [3, 0.6515407971872733, 6, 7], [-0.004283981593916932], [-0.027948431657082405], [0.012524168044475191], [7, -0.24146642135826463, 10, 11], [0.023958213361874016], [-0.004872403072539604], [0.020191032133814103]]], [[[9, 1.5081765317781008, 1, 12], [6, 1.498266374586966, 2, 11], [19, -0.6494156129973525, 3, 8], [3, 1.8604889935130184, 4, 7], [12, 0.6481306217542712, 5, 6], [-0.031140145571595845], [0.002027409987898], [0.01188726820649526], [2, 1.1396055935596872, 9, 10], [0.003391583108916634], [-0.0164666023475921], [0.015145117667203924], [0.02113164516270823]]], [[[4, 1.343642815935322, 1, 12], [6, 0.9246136246956902, 2, 9], [6, 0.17852381430550857, 3, 4], [0.0011253977506071487], [17, 0.08693966922638233, 5, 8], [2, -0.254565502674182, 6, 7], [0.018249209626654314], [-0.01331341368769321], [-0.03134225764748483], [7, -0.24146642135826463, 10, 11], [0.023026333564970143], [-0.00493926632178578], [0.01941457318505316]]], [[[9, 1.4124059765387806, 1, 12], [11, 1.3286593319037645, 2, 11], [2, 0.09161065018819284, 3, 10], [6, -0.5967432451163971, 4, 5], [-0.021764611716807266], [18, 0.6797935174341605, 6, 9], [2, -0.20538036050764116, 7, 8], [0.024803856096977876], [-0.01450862499750221], [-0.012486514057254245], [0.008303300305478307], [-0.022591246494749074], [0.01905688880391905]]], [[[11, 0.8567880308024913, 1, 10], [4, 0.7116344826987642, 2, 9], [2, 0.24387416028851744, 3, 4], [-0.0046729886632396744], [9, 0.7054150536570771, 5, 8], [11, -0.08576490245092792, 6, 7], [-0.0045443083306755585], [0.02943507081745521], [-0.01711189035865546], [-0.021084824135501872], [7, 0.5651867497483825, 11, 12], [0.022899857906093637], [-0.009376566336124059]]], [[[3, -1.078951920976765, 1, 2], [0.014967578985920356], [7, -0.9097713592221601, 3, 4], [0.010522127819503097], [12, 0.18727805178638468, 5, 10], [7, 0.08249432349005381, 6, 7], [-0.009809398910705163], [7, 0.44459559987130626, 8, 9], [0.0325942446827137], [-0.005457333298065719], [5, -0.2706243528901203, 11, 12], [0.0034019035340579038], [-0.022726186444013374]]], [[[4, 1.343642815935322, 1, 12], [17, -1.2667787834412068, 2, 3], [0.01705206717477624], [17, -0.9776095379300282, 4, 9], [9, -0.2407665705653644, 5, 6], [0.008021720079333992], [9, 0.2505864155924681, 7, 8], [-0.03457050834803722], [0.007920045280049555], [17, -0.6859980095153793, 10, 11], [0.011671885939900992], [-0.003913455972072307], [0.018266876833237293]]], [[[9, 1.5081765317781008, 1, 12], [6, 1.498266374586966, 2, 11], [7, 1.1641322908800802, 3, 10], [7, 0.44459559987130626, 4, 7], [4, -1.1597473138026757, 5, 6], [-0.02514153045323498], [0.00388567675372383], [2, -0.3358706857037358, 8, 9], [0.005222462164554361], [-0.029625824173196317], [0.011634543195604039], [0.014388807224693776], [0.01921446258704085]]], [[[4, 1.407697158040268, 1, 12], [6, 0.9246136246956902, 2, 7], [4, 0.7116344826987642, 3, 6], [7, 0.08249432349005381, 4, 5], [-0.009971615496689241], [0.011038614295681726], [-0.01701807680864906], [7, -0.24146642135826463, 8, 9], [0.022078413659865286], [11, 0.36778727752327867, 10, 11], [-0.014981144042934243], [0.013705311632781794], [0.018534610462210093]]], [[[3, -0.5742507007419579, 1, 4], [7, 0.5651867497483825, 2, 3], [0.022256260364162537], [-0.01438908427582109], [7, 0.08249432349005381, 5, 10], [6, 1.498266374586966, 6, 9], [9, 0.09060585492921547, 7, 8], [-0.021601442854404018], [0.005167210807418793], [0.01773705044523679], [6, -0.12161899549610629, 11, 12], [0.023024028292962535], [-0.007271930225173058]]]], [0.1563753748493693]], 105: [5843, 4134, 4133, 0.18330850397859397, 0.18352350363817715, False, 1, 0.25, [0.0640502555443164, 0.10460910451054202, 0.03603933336077633, -0.033441064236496836, 0.07216436949781985, 0.01881375698183784, 0.004156481134429203, 0.005489767464383773, 0.06900891452543262, 0.041310648016744764, 0.0, 0.06948039759727324, -0.17902846117004909, 0.0, 0.0, -0.011746198217094914, -0.014577871001573152, 0.2750068708341439, 27.132459360251705, 0.6149606916621555], [0.3501864637608484, 0.552124208176146, 0.30744638282798165, 0.2909810619772239, 0.46345104452237773, 0.08641928882428099, 0.13632136335495745, 0.15901928233761453, 1.3690178878933614, 0.3634008296274398, 0.01, 0.3820092574969726, 0.48142305215203396, 0.01, 0.01, 2.6402492379248006, 0.1469756911686923, 0.22606241534282984, 16.745329252990885, 5.984008198517154], [[1.2032049817831685, -0.19601135820684393, 0.07280029934734387, -0.07467300881159619, -0.05228552687970627, 0.23592574868874036, 0.01953553025085756, -0.012728462880493542, 0.006352371066654081, 0.22436078964256057, 0.0, 0.11904303636375067, 0.0331600318025265, 0.0, 0.0, -0.009499091913779668, -0.020211663233752085, 0.06041743723785816, -0.08038715887790514, -0.31615249680550794]], [0.7845143906640867]], 106: [5750, 4445, 4447, 0.15078337535621564, 0.1507351061490642, False, 1, 0.25, [0.06887585984861867, 0.11384793963313848, 0.0461766623942611, -0.03031496861090859, 0.06748543420900718, 0.019238920961684548, 0.0076103216473315345, 0.004840791209094683, 0.08766375545851528, 0.037563095652911396, 0.0, 0.07649163100516956, -0.21069140067352507, 0.0, 0.0, 0.05949781659388646, -0.015120087336244542, 0.3478296090864641, 26.47631004366812, 0.7736826709420952], [0.4486543004832404, 0.7043328002733833, 0.36611159211606153, 0.3120998005748595, 0.5235206072437841, 0.11557197815892632, 0.1559024557981837, 0.16873693489891678, 1.629979974304539, 0.4181286347258532, 0.01, 0.49505125894484425, 0.5189392746361252, 0.01, 0.01, 2.901956381394432, 0.15405929071304691, 0.2916318371761761, 16.521815865232956, 7.499724617670795], [[1.3727999096918486, 0.22341254780456465, 0.1401659192830777, -0.10107239646840836, -0.05801594249347515, 0.35938668772118876, 0.015661783545750384, -0.0028257901785693745, 0.04066124236870237, 0.18141084885914374, 0.0, 0.1548027784477216, 0.03176472674156074, 0.0, 0.0, -0.03516623239321838, -0.010966036587334202, 0.0222679544746038, -0.043347258841586855, -0.46276523357100324]], [0.728423710079781]], 107: [1399, 801, 809, 0.2430518005061329, 0.24208301790815498, False, 0.002, 0.5, [0.0017092270523851795, 2.5130364177260622e-05, 9.318949004787862e-05, -0.0014033916493815884, 0.0009646605795915359, 0.0011182754536350013, -0.003304099288103831, -0.0002935689425106183, -0.0008331597583836701, -0.006503299257101599, 0.0, 0.0014965811394294743, 0.06578504729345276, 0.0, 0.0, 0.24057488023328474, -0.09935430118725265, 0.30306296220814527, 41.335138512809834, 0.031975201020674957], [0.3820152028664088, 0.5731810900115413, 0.24564745507630795, 0.2500959401273099, 0.45952355977031445, 0.07978391976476697, 0.17159161305637144, 0.21272608897004347, 0.8644903753743848, 0.3780699025152318, 0.01, 0.40335852824794155, 0.2905386856568141, 0.01, 0.01, 1.6825269386422164, 0.4357508174496824, 0.23257553099112677, 14.79115011312567, 8.654354756992568], [[0.10849340395798532, -0.02751856108581912, 0.043633723736244995, -0.05545164670871359, 0.10582548423964562, -0.010696330202537704, 0.025901872911051144, -0.016762281989084603, -0.016114457147330195, -0.04831593519482677, 0.0, 0.06095506400554195, -0.007411966995971728, 0.0, 0.0, 0.04309978188197388, -0.10451093852192668, 0.02643049554590022, -0.014449420082509422, 0.09436341872176972]], [0.1431616924499025]], 108: [2469, 1362, 1360, 0.24719683088808678, 0.24671298662301813, False, 0.002, 0.5, [-0.0017770882585645543, -0.02393592120821027, -0.002064587881193454, 0.0023989230216469965, -0.0026715078285320486, -0.002534550686136829, 0.00024318011915823472, -0.00041302325093816304, -0.004453892094341533, -0.002430069462533689, 0.0, -0.004463510902840455, -0.10039149113012248, 0.0, 0.0, 0.006782062961838243, -0.003745318352059925, 0.232450445048091, 46.04575361878733, -0.055439708661735206], [0.2941304790250226, 0.4608028789615111, 0.19806403762416205, 0.2128118167433576, 0.4161381223082885, 0.10453922829204074, 0.1517077637375158, 0.17882062275611924, 0.4693030703867778, 0.3687491469047215, 0.01, 0.31109115839022655, 0.2788249445019948, 0.01, 0.01, 0.34773217267244017, 0.2690013366574353, 0.18022954067275432, 10.890706243140537, 7.0655215577058925], [[0.10730541005342432, -0.07331045530575256, -0.006317365842865394, -0.04212024015841995, 0.08821921608065775, -0.07459300354670814, 0.028961354356509213, -0.023297811161475553, 0.0031726891167247, -0.049493111593602916, 0.0, 0.024975094092394755, 0.0016920159892551737, 0.0, 0.0, -0.005484897330620489, 0.02150160158067015, 0.004578359808235498, 0.039668577778858946, 0.08179350861276763]], [0.11651602090750905]], 109: [2469, 1389, 1385, 0.2450153798041415, 0.244981398953062, False, 0.002, 0.25, [-0.0017770882585645543, -0.02393592120821027, -0.002064587881193454, 0.0023989230216469965, -0.0026715078285320486, -0.002534550686136829, 0.00024318011915823472, -0.00041302325093816304, -0.004453892094341533, -0.002430069462533689, 0.0, -0.004463510902840455, -0.10039149113012248, 0.0, 0.0, 0.006782062961838243, -0.003745318352059925, 0.232450445048091, 46.04575361878733, -0.055439708661735206], [0.2941304790250226, 0.4608028789615111, 0.19806403762416205, 0.2128118167433576, 0.4161381223082885, 0.10453922829204074, 0.1517077637375158, 0.17882062275611924, 0.4693030703867778, 0.3687491469047215, 0.01, 0.31109115839022655, 0.2788249445019948, 0.01, 0.01, 0.34773217267244017, 0.2690013366574353, 0.18022954067275432, 10.890706243140537, 7.0655215577058925], [[0.10730541005342432, -0.07331045530575256, -0.006317365842865394, -0.04212024015841995, 0.08821921608065775, -0.07459300354670814, 0.028961354356509213, -0.023297811161475553, 0.0031726891167247, -0.049493111593602916, 0.0, 0.024975094092394755, 0.0016920159892551737, 0.0, 0.0, -0.005484897330620489, 0.02150160158067015, 0.004578359808235498, 0.039668577778858946, 0.08179350861276763]], [0.11651602090750905]]}
class Power103:
 def __init__(self,l):
  self.l=l
  self.scale,self.avg={100:(14,23),101:(21,27),102:(21,26),103:(13,113),104:(13,81),105:(16,73),106:(17,67),107:(2.35,3),108:(4.5,4.5)}.get(l,(1.65,1.36))
  self.state={}
 def prior(self,t,d):
  last,a=self.state.get(t,(d,[0.]*11))
  if d-last>60:
   f=.7 if self.l in (100,103,107,108) else .48
   return [v*f if i<8 else 0. for i,v in enumerate(a)]
  return a
 def features(self,d,h,o,n=0,cross=0):
  a,b=[self.prior(t,d) for t in (h,o)]
  rest=[min(14,d-self.state.get(t,(d-7,None))[0]) for t in (h,o)]
  z=[u-v for u,v in zip(a,b)]
  return z+[z[2]-z[3],a[2]+b[2]+a[3]+b[3],float(n),float(cross),rest[0]-rest[1],int(rest[0]==1)-int(rest[1]==1),abs(z[0]),a[8]+b[8],z[0]*min(a[8],b[8])]
 def update(self,d,h,o,x,y,neutral=0,cross=0):
  a,b=self.prior(h,d),self.prior(o,d)
  for t,v,w,f,g,sign in [(h,a,b,x,y,1),(o,b,a,y,x,-1)]:
   edge=sign*((0 if neutral else .16)+cross*.95)
   m=(f-g)/self.scale
   r=list(v)
   for j,rate in [(0,.072),(1,.21)]:
    r[j]=.994*v[j]+rate*1.7*math.tanh((m-v[j]+w[j]-edge)/1.7)
   for j,val,off in [(2,f,edge*.5),(3,g,-edge*.5)]:
    r[j]=.99*v[j]+.10*math.tanh((val-self.avg)/self.scale-v[j]-w[5-j]-off)
   r[4]=.997*v[4]+.16*((1 if f>g else 0 if f<g else .5)-sigmoid(1.55*(v[4]-w[4]+edge)))
   r[5]=.91*v[5]+.09*w[0]
   r[6]=.91*v[6]+.09*min(2,abs(m-v[0]+w[0]-edge))
   r[7]=.90*v[7]+.10*math.tanh(m)*sign
   r[8]=min(25,v[8]+1)
   r[9]=.8*v[9]+.2*math.tanh(m)
   r[10]=.85*v[10]+.15*int(f==g)
   self.state[t]=d,r
def powerprob103(l,x,p):
 n,a,b,loss,alt,ok,kind,w,mu,sd,coef,bias=powerfits103[l]
 z=[max(-4.,min(4.,(u-v)/s)) for u,v,s in zip(x,mu,sd)]
 if kind=='tree':
  logits=list(bias)
  for level in coef:
   for j,nodes in enumerate(level):
    node=nodes[0]
    while len(node)>1:
     k,t,left,right=node;node=nodes[left if z[k]<=t else right]
    logits[j]+=node[0]
 else:logits=[v+sum(b*t for b,t in zip(row,z)) for row,v in zip(coef,bias)]
 if l:return (1-w)*p+w*sigmoid(logits[0])
 probs=[math.exp(v-max(logits)) for v in logits]
 return [(1-w)*u+w*v/sum(probs) for u,v in zip(p,probs)]
def trialreport103():
 rows=[]
 for k,model in powerfits103.items():
  n,a,b,x,y=model[:5]
  name='Soccer · three-way' if not k else 'MLB · starters known' if k==109 else 'MLB · no starters' if k==108 else titles96[k]
  rows.append([e(name),f'{n:,}',f'{a/n:.2%}',f'{b/n:.2%}',f'{b-a:+}',f'{x-y:+.5f}'])
 return '<details><summary>Team strength experiment · 2026 historical tests</summary><p>Earlier results estimate opponent strength, scoring, defense, rest and consistency. One-sided results have limited influence. Fit through 2024, model choice in 2025, comparison in 2026. The original engines have seen these seasons in prior studies. Replays use available archives and may differ from live reports. College football uses schedule data without individual box scores. Known MLB starters are retrospective. Positive changes favor the trial.</p>'+table(['League','Games','Baseline','Trial','Extra correct','Brier gain'],rows)+'<p>Soccer uses 20 domestic competitions. NFL data from nflverse, college schedules from sportsdataverse and soccer results from Football-Data.co.uk. The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at www.retrosheet.org.</p></details>'
def compare103(c):
 report=Learn102();today=today83();d=today.toordinal()
 for day,l,base,trial,actual in c.execute("""select a.d,t.l,t.base,t.prob,r.outcome from power103 t join audit97 a on a.l=t.l and a.u=t.u join outcomes102 r on r.l=t.l and r.u=t.u where r.observed<? and a.d>=? and a.d<? order by a.d""",(str(today),str(today-datetime.timedelta(days=365)),str(today))):
  y=json.loads(actual)[0]
  if y is None:continue
  row=report.days[l].setdefault(datetime.date.fromisoformat(day).toordinal(),[0,0.,0,0,0])
  row[0]+=1;row[1]+=(base-y)**2-(trial-y)**2;row[2]+=int((base>=.5)==y);row[3]+=int((trial>=.5)==y);row[4]+=1
 return {k:report.test(k,d) for k in report.days}
def forward103(c):
 rows=[]
 for l,(ok,g,d,gain,a,b,n) in compare103(c).items():
  rows.append([titles96[l],g,d,f'{a/g:.1%}',f'{b/g:.1%}',f'{gain:+.5f}','Team strength' if ok else 'Existing'])
 return '<h3>Team strength · new finals</h3><p>Only pregame trials with a verified result before today count. A trial must beat the existing selection on the same games before it can replace it. Game cards keep the original.</p>'+(table(['League','Games','Dates','Existing','Trial','Brier gain','Next selection'],rows) if rows else '<p>Waiting for graded pairs.</p>')

class Form99:
 def __init__(self,l):
  self.l=l;self.hist=collections.defaultdict(list);self.skill=collections.defaultdict(lambda:[0.,0.])
  self.scale={100:14,101:21,102:21,103:13,104:13,105:16,106:17,107:2.35,108:4.5}.get(l,1.65)
 def prior(self,t,d):
  rows=self.hist.get(t,[])
  if not rows:return (0.,0.)
  gap=d-rows[-1][0]
  return tuple(v*(.62 if gap>60 else 1) for v in self.skill[t])
 def features(self,d,h,o,neutral=0,cross=0):
  def vector(t,side):
   a=self.hist.get(t,[])[-40:];age=d-a[-1][0] if a else 999
   z=[*self.prior(t,d),min(age,18),int(age==1),sum(d-r[0]<=7 for r in a),sum(d-r[0]<=15 for r in a),len(a),sum(d-r[0]<=60 for r in a),int(bool(a and a[-1][1]!=side and age<=4))]
   for k in [5,24]:
    rows=a[-k:];w=[(.93**j)*(.45 if d-r[0]>90 else 1) for j,r in enumerate(reversed(rows))]
    for col in range(2,15):
     vals=[(weight,r[col]) for r,weight in zip(reversed(rows),w) if r[col]!=None]
     z.append(sum(v*u for u,v in vals)/(3+sum(u for u,v in vals)))
    z.append(sum(r[2] for r in rows if r[1]==side)/(4+sum(r[1]==side for r in rows)))
   return z
  a,b=vector(h,0),vector(o,1)
  return [float(neutral),cross]+[u-v for u,v in zip(a,b)]+[abs(a[0]-b[0]),abs(a[1]-b[1]),a[6]+b[6],a[11]+b[11],a[7]+b[7]]
 def update(self,d,h,o,x,y,stats=None,neutral=False):
  old=[self.prior(t,d) for t in (h,o)]
  for s,t in enumerate((h,o)):
   diff=(x-y)*(1-2*s);margin=max(-2.7,min(2.7,diff/self.scale));opp=old[1-s][0]
   residual=margin-(old[s][0]-opp+(0 if neutral else .16*(1-2*s)))
   self.skill[t]=[.995*old[s][0]+.085*residual,.98*old[s][1]+.18*(margin-old[s][1]+old[1-s][1])]
   row=[d,s,margin,opp,(x+y)/self.scale,margin+opp,abs(margin),int(diff>0),int(diff==0),residual]
   self.hist[t].append(row+((stats or [None,None])[s] or [None]*5))
def stats99(l,a,b):
 def diff(z,w):
  try:
   n=lambda k:float(z[k])
   if 103<=l<=106:
    f=n('FGA');return [(n('FGM')+.5*n('3PM'))/f,n('TO')/f,n('FTA')/f,n('REB'),n('AST')/f]
   if l==107:return [n('Shots'),float(w['Shots']),n('Shots')-float(w['Shots']),None,None]
   if l==108:return [n(k)/n('B_PA') for k in ('B_H','B_HR','B_W','B_K','B_D')]
   if l<=102:
    return [n(k) if k in z else None for k in ('pass','rush','turnovers','pressure','volume')]
   return [n(k) if k in z else None for k in ('Shots','On target','Corners','continuity','minutes')]
  except (ValueError,TypeError,ZeroDivisionError,KeyError):return [None]*5
 return [diff(a,b),diff(b,a)]
def box99(db,l,i):
 if l<=102:
  box=[collections.Counter(),collections.Counter()]
  for side,z in db.execute('select side,stats from player_stats where game=?',(i,)):
   try:box[int(side=='A')].update({k:float(v) for k,v in json.loads(z).items() if k in ('Att','Carries','PassY','RushY','Int','Sacks') and v!=None})
   except (ValueError,TypeError):continue
  for b in box:
   if b['Att']+b['Carries']>=15:
    b.update({'pass':b['PassY']/max(1,b['Att']),'rush':b['RushY']/max(1,b['Carries']),'volume':b['Att']+b['Carries']})
    if 'Int' in b:b['turnovers']=b['Int']
    if 'Sacks' in b:b['pressure']=b['Sacks']
  return stats99(l,*box)
 z={s:json.loads(r) for s,r in db.execute('select side,stats from team_stats where game=?',(i,))}
 return stats99(l,z.get('H',{}),z.get('A',{}))
def soccerboxes99(c,l,db,hist):
 out={};last={}
 for d,h,a,raw in c.execute('select d,h,a,refs from unified where l=? order by d,id',(l,)):
  clubs=[key94(h),key94(a)];z=[{},{}];xi=[None,None]
  for src,u in json.loads(raw).items():
   try:
    if src=='Atlas':sides=local94(db,int(u))
    elif src in ('ESPN','Football-Data','TM'):
     hit=(c if src=='TM' else hist).execute('select body from '+('supplement' if src=='TM' else 'matches')+' where uid=?',(u,)).fetchone()
     if not hit or not hit[0]:continue
     sides=json.loads(zlib.decompress(hit[0]))[0]
    else:continue
    for s,(team,formation,players) in enumerate(sides):
     for k,alt in [('Shots','totalShots'),('On target','shotsOnTarget'),('Corners','wonCorners')]:
      v=team.get(k,team.get(alt))
      if usable94(v):z[s].setdefault(k,float(v))
     names={key94(p[0]) for p in players.values() if p[1] is True and p[0]}
     if len(names)==11 and not xi[s]:xi[s]=names
     mins=[float(p[3]['Minutes']) for p in players.values() if usable94(p[3].get('Minutes'))]
     if len(mins)>=11:z[s]['minutes']=sum(sorted(mins)[-11:])
   except (ValueError,IndexError,TypeError,KeyError,zlib.error):continue
  for s,t in enumerate(clubs):
   if xi[s]:
    if last.get(t):z[s]['continuity']=len(last[t]&xi[s])
    last[t]=xi[s]
  out[(d,clubs[0],clubs[1])]=stats99(l,*z)
 return out

models99={0: [0.5, [0.0, 0.0, -0.0010942212347330033, -0.031346906550059735, -0.002362757042123528, 0.0, 0.0022150847269908074, -0.0001476723151327205, -0.034333813268357515, -0.00011075423634954037, -0.00040609886661498136, -0.0231733368676187, 0.0001062871719004654, -0.0007940384820905896, -0.0230670496957182, -0.0003462670958050001, -0.009033390294982223, -0.00010078811375671486, -0.0021010108167971433, 0.0, 0.0, 0.0, 0.0, 0.0, 0.12373268022250813, -0.013667488568949412, 2.39836098378032e-05, -0.0007246684391715127, -0.013643504959111579, -0.000692522600426098, -0.0054929313227061165, 0.0002898285185737195, -0.0009121380232027331, 0.0, 0.0, 0.0, 0.0, 0.0, 0.24646946222232438, 0.35385966175620387, 0.448406238472017, 65.86126185993281, 1.9042887873734415, 14.563259127994979, 0.12283011407812122, 0.24468468142396113, 0.2621368373285946, 2.6577006779054297], [1.0, 1.0, 0.45446125491680556, 0.5687036026866679, 2.106373453484274, 1.0, 0.5142725053921166, 0.519206885034819, 8.32165697918718, 0.7665670536395627, 0.3177589976000301, 0.45068287459996087, 0.10100646984274408, 0.37925525621226686, 0.449338169912076, 0.26053711644357097, 0.19909747877152043, 0.16415889709327716, 0.33920344187799417, 1.0, 1.0, 1.0, 1.0, 1.0, 0.3657843093021477, 0.43331509010632707, 0.06146518174473354, 0.3071061773763074, 0.43461914404145385, 0.20497817956786563, 0.1826894774751487, 0.12461069679331054, 0.2339513983999829, 1.0, 1.0, 1.0, 1.0, 1.0, 0.4403538038411898, 0.285165862828025, 0.3511954748547225, 19.393830752251144, 0.42517637013210413, 4.732546167228466, 0.2763657145167321, 0.03161207402148959, 0.022279772395085117, 0.1993669507323039], [[0.0, 0.0, 0.08591443096006947, 0.03705300338752492, -0.01969309219767311, 0.0, -0.006752688041143397, 0.0009723825575367953, 0.0032318770169221956, -0.005704028973766969, -0.008093190501658038, 0.03415625082496613, -0.011920018337023153, -0.014644930215208636, 0.03159122238827736, 0.002291881942184557, -0.01589782831258828, -0.002762974796139736, -0.025479341933079363, 0.0, 0.0, 0.0, 0.0, 0.0, -0.0008845570205513624, 0.05826025867800561, -0.0012652511389897611, 0.008523108031373688, 0.0577658963997655, 0.017409520803009036, 0.012264612426393639, 0.0011170953479492794, -0.06560279712203992, 0.0, 0.0, 0.0, 0.0, 0.0, 0.04838735822146432, 0.01059780083480236, 0.015435843280268181, 0.007917842705579882, 0.007641590917569556, 0.005016702651360699, 0.13959136855405738, -0.03350688543076189, 0.0018828275953690003, -0.018071775411968548], [0.0, 0.0, 7.887472377692502e-05, -0.0056220697236790546, 0.003454274204863119, 0.0, 0.002720575545754441, -0.004015828374737164, 0.005641081830932345, 0.007351340995886327, -0.0019230888840795698, -0.00771911470856393, 0.011352176457380953, 0.008856532214161906, -0.00493872103323692, -0.01683111349306217, 0.006407458654703238, 0.004657020848975421, 0.0013507921522226895, 0.0, 0.0, 0.0, 0.0, 0.0, -0.0005017365139919143, 0.0018735888418342276, 0.004190584605629972, 0.00012625815893391813, 0.002706727324519031, 0.012597578156171229, 0.0010937205154294262, 0.006655641960575746, -0.0030311766527872457, 0.0, 0.0, 0.0, 0.0, 0.0, -0.0012084534446346502, -0.021673944687211025, -0.008811871888736191, 0.003023713753712946, -0.012759921711255394, -0.00417908422040114, 0.009596086185478452, 0.059050641288098546, 0.011525425269527559, 0.009008853563121162], [0.0, 0.0, -0.08599330568384637, -0.03143093366384582, 0.01623881799280998, 0.0, 0.004032112495388951, 0.003043445817200345, -0.008872958847854532, -0.001647312022119365, 0.01001627938573759, -0.026437136116402186, 0.0005678418796422108, 0.005788398001046725, -0.026652501355040388, 0.01453923155087761, 0.009490369657884983, -0.0018940460528356936, 0.02412854978085671, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0013862935345432777, -0.06013384751983985, -0.002925333466640218, -0.008649366190307583, -0.06047262372428457, -0.03000709895918023, -0.013358332941823056, -0.007772737308525005, 0.06863397377482716, 0.0, 0.0, 0.0, 0.0, 0.0, -0.04717890477682966, 0.01107614385240866, -0.006623971391531984, -0.010941556459292833, 0.0051183307936858245, -0.0008376184309595214, -0.14918745473953599, -0.02554375585733663, -0.013408252864896556, 0.009062921848847392]], [0.2944323796787545, -0.1785628768541671, -0.11586950282460219]], 100: [0.75, [0.01987353206865402, 0.0, 0.009617144232741686, -0.011624484173484696, 0.07497741644083107, 0.0, -0.011743450767841012, 0.006323396567299007, -0.013550135501355014, -0.00993676603432701, -0.026196928635953028, -0.010521209806814737, 0.0009026546269674844, 0.0022264898270504276, -0.009618555179847242, 0.0026087995777016554, -0.000991182376435916, -0.0001596757367863658, 0.005300154010147451, -0.0063543941386335736, 0.015095116651505652, 0.0, 0.0023068619134422696, -0.1082530125168977, 0.10425902881477787, -0.0030424271558491113, 0.0003106072409372133, 0.0007323401687897841, -0.0027318199149118966, 0.0008319681149774154, 0.0004750040367654627, -0.00040100007536941334, 0.00518231956678318, -0.0004625974193810002, 0.010755403896036209, 0.0, 0.0033264317637458274, -0.05168200095957492, 0.1948080382867916, 0.29673961579294256, 0.40914485544598905, 56.41644083107498, 3.5308204555739056, 11.204155374887081], [0.1395656648025239, 1.0, 0.3801214250022414, 0.5207265612624405, 2.3982033463337054, 1.0, 0.46450071799619996, 0.5350883524408125, 0.9953808166527812, 0.5367191776676712, 0.165279564071029, 0.4229435819157123, 0.08881644588931084, 0.38717570306279475, 0.4277545003665879, 0.22839511129172854, 0.2013637144419425, 0.019928135526206692, 0.3347858291474666, 0.787180098667565, 0.4968045988242858, 1.0, 0.6519143195911696, 3.3972703025806803, 0.355232821980028, 0.4051162063885732, 0.06058189922527203, 0.34036128072400823, 0.41517350932544916, 0.19381337423499206, 0.18136933230254554, 0.015664928204375428, 0.2633557381183277, 0.7455156166083345, 0.4567646622253079, 1.0, 0.5320050910491919, 3.0325024385635357, 0.4176274764622699, 0.23776119874358106, 0.32232245888021327, 26.771896386188303, 0.7171397067850824, 5.004592370261556], [[0.003238735023405361, 0.0, 0.047367365760939965, 0.03708292567162631, 0.014302499924882915, 0.0, -0.008755442018302109, -0.015489727453711065, 0.03343493887637436, 0.0011427764781681215, 0.0011899794757243983, 0.02513775672155329, 0.009019009040698292, 0.016826165825089417, 0.026727688867749757, -0.004484992840905041, 0.035154642889704275, -0.001679839008374679, 0.002781509017226099, 0.039489157491069155, 0.01950795182539032, 0.0, 0.00038502995024565647, 0.019530221261542878, 0.017086352065627593, 0.03943377701870408, 0.01685841079498061, 0.037837616894387256, 0.040938490321516786, -0.0080718640890599, 0.04543027110309516, -0.019492636760266715, 0.017566004770017223, 0.05247473815434634, 0.02549150832616541, 0.0, 0.007199283252592737, 0.032466302168375365, 0.029759890884284386, 0.014968230192700134, 0.012704809582451373, 0.01372560614410907, 0.001493398532664187, 0.02440215888828147]], [0.19473353769865173]], 101: [0.75, [0.07051637978900611, 0.13159355913381454, 0.04413383384766547, 0.055644522778277625, -0.718212104386452, 0.0, 0.06524153248195447, 0.0971682398667407, 2.4802887284841755, 0.15491393670183232, 0.0, 0.03385641952969815, 0.011416433579882026, 0.05209602611676279, 0.04527285310957996, 0.0005246207218978481, 0.023870883252120806, 0.0, 0.03580899083847461, 0.23949259707676226, 0.17473166681528893, 0.0, 0.0632213480148148, 1.9151397745825236, 0.23200305910506608, 0.049077168078560655, 0.013933896861600709, 0.10298362736836553, 0.06301106494016136, 0.01653271201385825, 0.03886451477749506, 0.0, 0.04411635337723898, 0.4128841383905237, 0.28064141411378285, 0.0, 0.11669649015420416, 3.1320457397980146, 0.39488946999082464, 0.2889633489661468, 0.41377901226045866, 44.68739589117157, 2.662604358689196, 8.735702387562466], [0.2560152729242117, 0.3388686196939081, 0.37290435348557815, 0.5258363281088978, 3.8431557343309106, 1.0, 0.5299650182442855, 0.6388302912712372, 8.43344621909716, 0.9161936963967476, 1.0, 0.4441324617490974, 0.09189362116089524, 0.4038894575468216, 0.4407662634999955, 0.24077128385823604, 0.20589457824676996, 1.0, 0.3303237025443336, 1.391663287213278, 0.8550809573137796, 1.0, 1.025368528213113, 7.887804332004856, 0.36874316890169123, 0.4480723090970203, 0.0772727511465445, 0.4620907279706874, 0.4583601482781848, 0.2156845384348658, 0.20726150137563212, 1.0, 0.2944147575277434, 1.5879982533135004, 1.00051891040097, 1.0, 1.1307068351001224, 10.190889843991222, 0.44797269082047764, 0.2398033258586275, 0.32922194016655426, 26.369865314723285, 0.7466279227492482, 5.106538162247193], [[-0.07867285176156506, 0.5792455898811962, 0.18119842197749692, 0.2518976559030716, 0.006966189069639729, 0.0, 0.007999419441264042, -0.052878328642513565, 0.00010945383871162577, -0.04904914632676238, 0.0, 0.14985227509265284, -0.14177617886911115, 0.12930106768960636, 0.12315181730586446, -0.08455943800023931, -0.02149332509956244, 0.0, -0.03595264482769585, 0.0, 0.0, 0.0, 0.0, 0.0, -0.03643551975610387, 0.1729546418222891, 0.37568264345472724, -0.09479509542327035, 0.22931896921403597, 0.05370779267014776, 0.13783664719463665, 0.0, -0.021782549111664894, 0.0, 0.0, 0.0, 0.0, 0.0, 0.027273441698524616, 0.03898118027316191, -0.02007513096408213, -0.02602905044610948, -0.004189183561207499, -0.07226922574512337]], [0.7719992308017178]], 102: [0.75, [0.023836985774702037, 0.0, 0.019811856518190875, 0.007191808035908948, 0.031141868512110725, 0.0, -0.0019223375624759708, 0.00038446751249519417, 0.22491349480968859, -0.0057670126874279125, 0.0, -0.004677833986625562, 0.00650692532913182, -0.0015238505261356027, 0.0018290913425062433, 0.0024548217054121213, -0.002052242787866953, 0.0, 0.010539704345459514, 0.009513482603345608, 0.009320956746529873, 0.0, 0.004041983039595788, 0.26139484554680975, 0.11445988998358975, 0.005292838103950024, 0.00657417440771603, 0.0013287786753035744, 0.011867012511666067, 0.004486002514309184, 0.0034724605315981935, 0.0, 0.012782855717473634, 0.019439725224832255, 0.02103179285260472, 0.0, 0.004678095513432792, 0.3123131495030285, 0.19499104410084137, 0.30141723835955275, 0.42240527915944637, 39.033064206074584, 2.61112967782962, 8.264898116109189], [0.15254108916576456, 1.0, 0.3844043530227969, 0.5348637720533905, 4.3990875599943156, 1.0, 0.5394795747543595, 0.7137361601045947, 4.121073532582493, 1.0178932595017973, 1.0, 0.44473838308672003, 0.08610371396190343, 0.38348706340662836, 0.44305982009322226, 0.23137317458982706, 0.21129903347902523, 1.0, 0.32329642828487126, 1.6798036207472509, 0.8093558510457229, 1.0, 0.17229882764848078, 8.028978155993626, 0.3491409245166328, 0.47428010800834697, 0.07225567016311, 0.37464177921302516, 0.47931593285728186, 0.20454347852085888, 0.21666872361252162, 1.0, 0.30485261587468715, 1.584657204009183, 0.7857819768888016, 1.0, 0.1936888509736865, 7.74856743287181, 0.47703532005303106, 0.23938852249277298, 0.3281840290084761, 23.209203159414844, 0.6723406358540148, 4.73229861808071], [[0.02501848702510737, 0.0, 0.14381946299050294, 0.1842534298530474, 0.005932787975638594, 0.0, -0.09327271494842819, -0.05110752555195401, 0.06700120144413353, 0.006239184001693926, 0.0, 0.08505684178350466, 0.0715489459256317, -0.009602778311635547, 0.09937336131751183, 0.0012213173410941434, 0.0892479872693062, 0.0, -0.03743172988927693, -0.0014239313936480192, 0.02292668448881346, 0.0, 0.0, 0.0, -0.060869461779257214, 0.16824203403775456, 0.1904444888186519, -0.05326733738111549, 0.19525866765246092, 0.038443455730970154, 0.12196547384046653, 0.0, 0.11357213417435671, 0.03795859187618223, 0.06907391102460475, 0.0, 0.0, 0.0, 0.08642854666369436, -0.008016153262025918, -0.032770812412973006, 0.03672348768723271, 0.027578735460926724, 0.029838453482676858]], [0.320796828253869]], 103: [0.25, [0.0, 0.0, -0.004504254174860413, -0.015799522199424605, 0.10658871149089273, -0.038228018889138744, -0.02810883741848437, -0.013042500562176748, -0.010793793568697998, -0.03260625140544187, -0.004722284686305375, -0.01030280094498706, -0.0010549930457020196, -0.01107615561451483, -0.011357793990689022, -0.009082473908958836, -0.003834300529415227, 0.0, -0.003065021185860521, -0.0004723259276153577, -8.84245950039779e-05, -0.0004214842239736278, 0.0029827969306769246, -0.0002961456847627233, 0.1143492176064697, -0.008658723994465734, -4.383135486638846e-06, -0.011706873669340019, -0.008663107129952368, -0.0047915217624244135, -0.003193209416888728, 0.0, -0.0029154231736258198, -0.0006437687898220218, 0.00016196402673800567, 0.0001922411707909816, -0.001767593760854968, -0.00032039475798286045, 0.23990507441875142, 0.40334898801245744, 0.4928713046914803, 74.46818079604228, 20.21053588790171, 44.15898358443895], [1.0, 1.0, 0.512229277050706, 0.6187059036559226, 1.170766486014492, 0.48301514333505424, 0.7959711905083892, 1.0165311738367646, 0.49993970806009175, 1.5113893442265898, 0.6534578472166089, 0.5095677975942702, 0.13411814027640298, 0.6849360951649706, 0.49019043392112976, 0.2363946695118008, 0.21694977890358447, 1.0, 0.37073255309093855, 0.02810242880608075, 0.020286353350953554, 0.034983397185784075, 2.9362190138644, 0.02635093762738088, 0.3997773636541279, 0.47705888946682057, 0.08851175110093026, 0.6505907009733053, 0.4664058412325713, 0.17390481835394273, 0.19346254579581104, 1.0, 0.2297933042503433, 0.025423992819887463, 0.018258266865686476, 0.030502920372408218, 2.6296754401110536, 0.02587003935525885, 0.4841926486909218, 0.31576686723417846, 0.37433206799864416, 16.36664770472899, 1.908299062508044, 16.812505910249747], [[0.0, 0.0, 0.10004174318898802, 0.05432326073377277, 0.04359602035619104, -0.06797448315552604, -0.01435088397604536, -0.03214866920509726, -0.007278511571954165, -0.008582933299118274, -0.03588717125755596, 0.02715865627258996, 0.012093813445935292, -0.004004116771754587, 0.031585463584018494, 0.013701392019250325, 0.0028152512265324776, 0.0, -0.05881740042753444, 0.019740932086047845, -0.006403105626706363, 0.015533531281436544, -0.0007975731863551192, 0.0186055732920775, 0.02899779340101403, 0.08880608864784358, -0.005224307775678582, -0.04324320208747858, 0.08988799325820913, 0.01704698006738686, 0.07396890909314506, 0.0, -0.05615799849172549, 0.04744661650862762, -0.045656761628866484, 0.022376243703206723, 0.0008812584277514859, 0.02102253887815111, 0.11357333424385002, -0.0042818219063894235, -0.016208809752219305, 0.009691364814882638, 0.022137672284233235, -0.031085127643379826]], [0.2472466556485742]], 104: [0.5, [0.0, 0.0, 0.012057287192395795, -0.0006156982577897445, 0.2135523613963039, -0.009240246406570842, -0.06981519507186858, -0.06981519507186858, 0.002053388090349076, 0.012320328542094456, -0.004106776180698152, -0.004914973070414274, 0.0025663980018471454, 0.016683021264934143, -0.002348575068567103, 0.0006968680424142521, -0.0026840998356630584, 0.0, -0.00027055017944411917, -4.005641083022854e-05, 1.9780293423757897e-05, 0.0012417342872953095, -0.021384217242821524, -0.0004415919225973312, 0.07172562635858329, 0.0021210824966269655, 0.0009513935748817552, 0.007177468102110856, 0.0030724760715087206, 0.004360688881432728, 0.0008483127542278789, 0.0, 0.0003232528131508121, 0.00026201605425635473, -0.00030191644516739855, -2.7260750754546173e-05, -0.010170613354953003, 0.00016568628510059982, 0.15337895738664248, 0.40199365278172466, 0.48393857734120393, 69.89733059548254, 14.468049492128795, 26.683778234086244], [1.0, 1.0, 0.5044617018836128, 0.6077472236962438, 1.799948980804912, 0.1946851240280158, 0.8723758342808908, 1.1012651706624017, 0.8404530246702896, 1.3691572356721207, 0.5855757384640315, 0.4905267887697722, 0.12516132238113997, 0.6050755453093776, 0.4774432161844129, 0.20556019922194838, 0.21936556552169834, 1.0, 0.3564552630191355, 0.03154059858422028, 0.028212492308744338, 0.042605927192569774, 2.7778391691280704, 0.030033135329303746, 0.3758299225018708, 0.49353242834338196, 0.08014643203710754, 0.5571608994463793, 0.4790642979898732, 0.1633235416097012, 0.215055556665108, 1.0, 0.24421314029318175, 0.0295266168064729, 0.02526143413257271, 0.0372535040189128, 2.670403163697642, 0.0303051374818038, 0.48670299515930515, 0.30500506547425893, 0.36764183705858167, 21.04219221573378, 1.7305169816098418, 12.787739720619882], [[0.0, 0.0, 0.14333271571035602, 0.12657554342972716, -0.0937850149939174, -0.10720408087005225, -0.07726072734331288, -0.051697407509144484, -0.09082595514955155, 0.051546999703956556, 0.06636725052412577, 0.238653034038999, 0.10922318696130952, -0.17906241916811982, 0.2738257042939659, 0.030423961163852146, -0.22109646019144438, 0.0, 0.038691476894435986, 0.0, 0.0, 0.0, 0.0, 0.0, -0.13841023887713644, 0.13225325520787648, -0.008626526801973013, 0.2042116319865519, 0.1348042113052112, 0.07345555329510345, 0.22726583948391596, 0.0, -0.29385202153730494, 0.0, 0.0, 0.0, 0.0, 0.0, 0.21856766849708156, -0.05296133261180917, 0.1159775363592077, -0.03207428285581658, 0.10069460177149149, 0.013744062472861992]], [0.19282282933567624]], 105: [0.75, [0.0, 0.0, 0.08586104247066738, 0.09886766314788303, -0.038647089669638174, -0.014577871001573152, 0.0029889879391714735, 0.02207656004195071, 0.30849501835343474, 0.048505506030414265, -0.019192448872574725, 0.05504264969640092, 0.01483791277141532, 0.016192735821701172, 0.06988056246781597, 0.004445184018180646, 0.020564008598992697, 0.0, 0.025041259271490986, 0.0031765215201328533, -0.0011562632500938558, 0.0018528231711076365, 0.27937279355261013, 0.002720158693051485, 0.2517445126975803, 0.06570875277737882, 0.028280930278892332, 0.025632305715286467, 0.09398968305627159, 0.006547915113112772, 0.026486802826206364, 0.0, 0.031034699820116775, 0.004151613629857873, -0.0018289445212036353, 0.002174470155083129, 0.3345760898249134, 0.0035382580226067687, 0.4540124570324726, 0.3415376059779485, 0.43478421060902256, 63.96072364971159, 10.07487142802973, 19.986628211851077], [1.0, 1.0, 0.43211759100301544, 0.5518107538357283, 3.096139290348443, 0.1469756911686923, 0.7518140839089738, 0.9691006369203612, 4.362915920958302, 1.4025247368547258, 0.5809858881137168, 0.43187492306001984, 0.120036188916073, 0.5963018011200559, 0.4271095436872474, 0.22374816759623808, 0.21172681116661574, 1.0, 0.28418592088739736, 0.039344108613098866, 0.03587460255914652, 0.06038912457701164, 3.1530852425623066, 0.03428531494291643, 0.34439472044470215, 0.4278356130873662, 0.1178443193723418, 0.6297721608311591, 0.4535735631668936, 0.1911887852044462, 0.1978341478184608, 1.0, 0.22771720587515848, 0.03897300145971276, 0.03433424375004924, 0.05519111376500536, 3.201437605068689, 0.03427095557399048, 0.3972934045415782, 0.2782980322805926, 0.3538822022512169, 24.348440265592558, 1.504299094782167, 9.760384571546261], [[0.0, 0.0, 0.4004080829853331, 0.04797162966376986, -0.0046802805546971825, -0.01324260288289565, -0.018815470497281685, 0.04014441125779383, 0.04352840018737886, -0.009744680590125341, 0.007838416775772149, -0.1525774714896358, -0.10792230505185955, -0.034181512396770815, -0.17343059102112895, 0.011053328891908106, 0.03445854381273799, 0.0, 0.1429551331973706, -0.022023699583343173, -0.060480817532400484, 0.009363824177100835, -0.040373700216068655, 0.03629396992386094, -0.020001921625662035, 0.4391740731461592, 0.31980171675755437, 0.03595678074423584, 0.5419735592793407, -0.022807185949172647, -0.006402370578801512, 0.0, -0.12390644413766416, -0.04359793213624089, 0.00015403913303997787, 0.047603874120874586, 0.022510195725196403, 0.04509266748755242, -0.025237566716978254, 0.013899330051515916, 0.05368219933998987, 0.027637587302627317, -0.11604044183454837, -0.01298116465278006]], [0.7984618804730106]], 106: [0.75, [0.0, 0.0, 0.09167654287605002, 0.09876022118863671, 0.05256550218340612, -0.015120087336244542, -0.00638646288209607, 0.012281659388646287, 0.24557860262008735, 0.06473799126637554, -0.02581877729257642, 0.05495036199007686, 0.01582984488707624, 0.030459440989803913, 0.07078020687715297, 0.009390668297276361, 0.01755946144701655, 0.0, 0.027581678463880613, 0.004276731079328501, -0.0027761833142096177, 0.00023322674364841306, 0.282556369612151, 0.002681422505057218, 0.23690614513636665, 0.06463155212841729, 0.02856773040551997, 0.04487616718415879, 0.09319928253393633, 0.011521402893804164, 0.022604457838689095, 0.0, 0.032043906396596246, 0.005281125504710913, -0.0034456527200798044, 0.0004492782925939774, 0.3585731162119105, 0.0034409154388751607, 0.42140320226959055, 0.4327021530633983, 0.5323370552843075, 63.238373362445415, 8.606905204704825, 19.33886462882096], [1.0, 1.0, 0.5530491897435029, 0.6784184971057857, 3.3925842211616124, 0.15405929071304694, 0.7674552738573239, 1.029325377563065, 4.9718868047100795, 1.5930940745851765, 0.5683034065692678, 0.5227226789627886, 0.15563154176851277, 0.5799403981716763, 0.5153947900238522, 0.2643266228751868, 0.22186984204272264, 1.0, 0.3154664657698547, 0.04376659606856453, 0.05080622963377201, 0.054925369696816426, 3.7112988600338745, 0.03672835517622325, 0.4050352088354677, 0.5306395228639033, 0.15851338225181758, 0.6321923767655776, 0.56880953926474, 0.2304182585068494, 0.21732993471430728, 1.0, 0.2705068912121613, 0.045442938877636334, 0.05129627570474246, 0.0511299482833019, 3.8955666143338075, 0.037821173112763805, 0.48801920487160405, 0.3564222797805273, 0.4319982616582341, 24.528592645714063, 1.3483442572907445, 9.494793817032784], [[0.0, 0.0, 0.4465646764685839, 0.3173560559133616, -0.018420795787810768, 0.00201801291068695, 0.029011767604232398, 0.005754732237903349, 0.05838178920503794, 0.0055450964427415554, -0.006513498240066538, 0.005019574144422751, -0.1656479502793451, 0.09665350902461714, -0.04103564803474854, 0.014771657398947188, -0.04365760925558921, 0.0, 0.10240224488480476, -0.15718109568480934, 0.0012760696967690477, -0.0613233544854627, -0.04419015140151882, -0.013844111059833917, -0.07465606264628957, 0.22105633733369726, 0.5591688733995872, -0.10182364267642041, 0.4252163374505735, 0.007980294438623707, 0.1269197344521864, 0.0, -0.048775428870662295, 0.13212790304730127, -0.1585373339826577, 0.07032187112439492, 0.07514236104774483, 0.1201785123010999, 0.04995155878741231, 0.0002678666426276681, 0.03468535927060925, 0.007037027700954408, -0.07973403128615773, -0.021493563886480202]], [0.7413620855568783]], 107: [1, [0.0, 0.0, 0.0011128349349650872, -0.009040803771629101, 0.2639033534680275, -0.09935430118725265, -0.041449697979587585, -0.04082482816079983, 0.0166631951676734, -0.018121224744844823, -0.0024994792751510102, -0.011522573713862934, 0.0028183970361868142, -0.007285476699409387, -0.008704176677676093, -0.003054586941627266, -0.005431484415702094, 0.0, -0.002248751753472142, -0.11851473543934345, 0.03547927698406621, -0.15399401242340977, 0.0, 0.0, 0.060681622496326505, -0.0050623632716530085, 0.0011753736983141022, -0.001553735411287272, -0.0038869895733389323, -0.0034722637534724023, -0.002605089510401235, 0.0, -0.001416350093744194, -0.056521510335215935, 0.009220688394819257, -0.06574219873003515, 0.0, 0.0, 0.13232235346715593, 0.3377299336013461, 0.4407958407642131, 74.36492397417204, 3.1031300833618785, 41.24244948968965], [1.0, 1.0, 0.42768823081186885, 0.5559926618486749, 2.006168079365626, 0.4357508174496824, 0.8717787744833461, 1.176206372928877, 2.29062491391045, 1.9123374886714748, 0.6716768283692026, 0.463103226873968, 0.1098826714349689, 0.37567918096995556, 0.45725130552916304, 0.20747058733495846, 0.20254410791198638, 1.0, 0.3830167969871262, 3.239036389003586, 3.0953907560685785, 5.160614990565814, 1.0, 1.0, 0.3789660361592505, 0.39360766936234654, 0.07725892452486494, 0.2903253859057867, 0.3911706797457899, 0.1462225508890381, 0.1666297775257084, 1.0, 0.2207401452756259, 3.1878919108794865, 2.963347749104441, 5.146582472538192, 1.0, 1.0, 0.41432133751787237, 0.26240608439251073, 0.33898171473898614, 16.350976644888295, 0.47120858460382026, 15.257914509354132], [[0.0, 0.0, 0.0491350016142704, 0.012773271066787238, 0.030142659952012516, -0.0821951655127823, -0.022053429561995033, -0.0354114528639932, -0.005554160826962003, 0.021037109052145453, 0.0064970303654252074, 0.01038104579262339, 0.018344616919404883, -0.02255184541608094, 0.014922322223988663, -0.01931861414440918, 0.006184313717301449, 0.0, -0.025914229100450006, 0.042507728219732054, -0.035259829143430364, 0.04791359180564625, 0.0, 0.0, 0.0033792189301512453, 0.04479578191521876, 0.014075245620779001, 0.00460058147707958, 0.04793184438236395, 0.01184565854756434, 0.03680014235704523, 0.0, -0.05514218639250373, 0.05492890307382715, -0.07032509561524825, 0.07523399538243754, 0.0, 0.0, 0.05618371069650383, 0.010745312525552584, 0.0011787032839782234, -0.010716607464137766, -0.026880582116322473, 0.004352944936758576]], [0.14426653296577485]], 108: [0.5, [0.0, 0.0, -0.00571938667020865, -0.0043616386721126825, 0.019536390322907177, -0.004453892094341533, -0.012551877720417047, -0.014373924486284037, -0.022775584573337383, -0.026014778823767588, -0.0023281708674967104, -0.0031910040880998047, -0.004397371333461021, -0.00163405599728642, -0.007588375421560817, -0.0008173906674209658, 0.002954299942153933, 0.0, -0.05063108429380232, 0.0001826856410563421, 0.00022734391236379708, 0.0006326674719853444, -0.0007188737419053058, 0.00017103682282927564, 0.003968729742762176, -0.0024898081047595587, -0.002436719225988913, -0.0005886635150001845, -0.004926527330748492, -0.0007260534746652211, -0.0014041319426249554, 0.0, -0.009487438679912407, -0.00022618363450154226, -1.9105020161487376e-05, -6.04379761627142e-05, 6.767058733100831e-05, 3.471768050631017e-05, 0.012922438603685705, 0.27545052664801734, 0.36478328942345223, 77.47656645409454, 2.324527219199149, 69.99665958092925], [1.0, 1.0, 0.3474993141190607, 0.46060126839828114, 0.6135783043153669, 0.27030442674983074, 0.8467107401909812, 1.1882254137333679, 1.0077076929144149, 1.14847342758643, 0.3779190404046077, 0.4384926857034236, 0.13981265071971702, 0.3290618733517156, 0.3950704352107624, 0.18597407178831724, 0.22328217336576114, 1.0, 0.3716720745003558, 0.02823823322365946, 0.011368859855293532, 0.02009074579042212, 0.03634399592511278, 0.013057696847851621, 0.38239952932947635, 0.34130527714501735, 0.10373242171220173, 0.2561263167380617, 0.3057690945893531, 0.1399664726343927, 0.16792703079176474, 1.0, 0.19450468085759573, 0.021598189888165253, 0.008937010148776802, 0.01621242436316107, 0.03193950828315314, 0.009708224834870756, 0.36588652278019024, 0.21193275364235553, 0.2812573627470344, 11.384039192135674, 0.45524495528606646, 20.97201894134681], [[0.0, 0.0, 0.05880092989272497, 0.008480392018469432, -0.0005403322959604023, 0.019505557270293596, 0.018884631778786586, -0.012221042229698614, -0.0017063509419524535, 0.0028297660485367576, 0.006210757134687257, 0.0014625282237075686, -0.02711441821988032, -0.01092679893877491, -0.007926891332874796, 0.010954266175825686, -0.012226296561739267, 0.0, -0.04096969756244061, -0.0025757244101632824, 0.03421387177194219, -0.008658503972943165, 0.0012320561112235174, 0.008914241107428876, -0.004318260184669737, 0.05194899285795851, -0.02257544354222652, -0.035087155235545904, 0.050349454663681854, 0.008946645822114893, 0.03930066110948704, 0.0, -0.07912961496568514, -0.003587249126966961, 0.041087019433807465, 0.036319988215833765, -0.0167779895359688, -1.3848030121477578e-05, 0.04378291948630317, 0.009045026182032154, -0.009163152395130308, -0.0020459568218465785, 0.007847036488128943, 0.03128700720754139]], [0.1167764078653214]], 109: [0.25, [0.0, 0.0, -0.00571938667020865, -0.0043616386721126825, 0.019536390322907177, -0.004453892094341533, -0.012551877720417047, -0.014373924486284037, -0.022775584573337383, -0.026014778823767588, -0.0023281708674967104, -0.0031910040880998047, -0.004397371333461021, -0.00163405599728642, -0.007588375421560817, -0.0008173906674209658, 0.002954299942153933, 0.0, -0.05063108429380232, 0.0001826856410563421, 0.00022734391236379708, 0.0006326674719853444, -0.0007188737419053058, 0.00017103682282927564, 0.003968729742762176, -0.0024898081047595587, -0.002436719225988913, -0.0005886635150001845, -0.004926527330748492, -0.0007260534746652211, -0.0014041319426249554, 0.0, -0.009487438679912407, -0.00022618363450154226, -1.9105020161487376e-05, -6.04379761627142e-05, 6.767058733100831e-05, 3.471768050631017e-05, 0.012922438603685705, 0.27545052664801734, 0.36478328942345223, 77.47656645409454, 2.324527219199149, 69.99665958092925], [1.0, 1.0, 0.3474993141190607, 0.46060126839828114, 0.6135783043153669, 0.27030442674983074, 0.8467107401909812, 1.1882254137333679, 1.0077076929144149, 1.14847342758643, 0.3779190404046077, 0.4384926857034236, 0.13981265071971702, 0.3290618733517156, 0.3950704352107624, 0.18597407178831724, 0.22328217336576114, 1.0, 0.3716720745003558, 0.02823823322365946, 0.011368859855293532, 0.02009074579042212, 0.03634399592511278, 0.013057696847851621, 0.38239952932947635, 0.34130527714501735, 0.10373242171220173, 0.2561263167380617, 0.3057690945893531, 0.1399664726343927, 0.16792703079176474, 1.0, 0.19450468085759573, 0.021598189888165253, 0.008937010148776802, 0.01621242436316107, 0.03193950828315314, 0.009708224834870756, 0.36588652278019024, 0.21193275364235553, 0.2812573627470344, 11.384039192135674, 0.45524495528606646, 20.97201894134681], [[0.0, 0.0, 0.05880092989272497, 0.008480392018469432, -0.0005403322959604023, 0.019505557270293596, 0.018884631778786586, -0.012221042229698614, -0.0017063509419524535, 0.0028297660485367576, 0.006210757134687257, 0.0014625282237075686, -0.02711441821988032, -0.01092679893877491, -0.007926891332874796, 0.010954266175825686, -0.012226296561739267, 0.0, -0.04096969756244061, -0.0025757244101632824, 0.03421387177194219, -0.008658503972943165, 0.0012320561112235174, 0.008914241107428876, -0.004318260184669737, 0.05194899285795851, -0.02257544354222652, -0.035087155235545904, 0.050349454663681854, 0.008946645822114893, 0.03930066110948704, 0.0, -0.07912961496568514, -0.003587249126966961, 0.041087019433807465, 0.036319988215833765, -0.0167779895359688, -1.3848030121477578e-05, 0.04378291948630317, 0.009045026182032154, -0.009163152395130308, -0.0020459568218465785, 0.007847036488128943, 0.03128700720754139]], [0.1167764078653214]]}
reports99={0: [7870, 0.5019059720457433, 0.5063532401524777, 0.6023135735978935, 0.6013459494132796, True, 0.000386, 0, 0.001], 100: [268, 0.6156716417910447, 0.6455223880597015, 0.22260972701942058, 0.22148280820832125, False, 0.002835, 0, 0.001], 101: [945, 0.744973544973545, 0.7566137566137566, 0.16928430927120658, 0.16813640333566782, False, 0.001592, 1, 0.1], 102: [674, 0.6973293768545994, 0.7091988130563798, 0.1927407552775853, 0.18673300293687825, True, 0.001877, 2, 0.01], 103: [1307, 0.7008416220351951, 0.6954858454475898, 0.2009307059450084, 0.20233006884169513, False, 0.000486, 0, 0.001], 104: [354, 0.6581920903954802, 0.652542372881356, 0.21083498910463266, 0.20897052698898125, False, 0.002606, 1, 0.1], 105: [5843, 0.7069998288550402, 0.7076844086941639, 0.187983931365826, 0.18328518405699806, True, 0.000848, 0, 0.1], 106: [5750, 0.764, 0.7730434782608696, 0.15708619854489822, 0.1507772099104159, True, 0.000907, 0, 0.1], 107: [1314, 0.5730593607305936, 0.5722983257229832, 0.24299970010926486, 0.2393420420100944, False, 0.002157, 0, 0.001], 108: [2469, 0.551640340218712, 0.5439449169704333, 0.2471967987158815, 0.24656095006108508, False, 0.000533, 0, 0.001], 109: [2469, 0.5621709194005671, 0.5605508302956662, 0.24501540045381354, 0.24498100111390297, False, 0.000277, 0, 0.001]}

propsfit99={100: {}, 101: {}, 102: {}, 103: {}, 104: {}, 105: {'6': [-0.024171571563835387, 1.0036079541233134]}, 106: {}, 107: {'0': [0.08720469180828198, 1.0043186057841584], '2': [0.0622601036358767, 1.0055226689824404], '3': [0.0622601036358767, 1.0055226689824404], '8': [-0.08239930889867705, 0.9834547156090315], '9': [-0.06256060071906235, 0.9183268801080221], '10': [-0.06256060071906235, 0.9183268801080221], '11': [-0.06256060071906235, 0.9183268801080221]}, 108: {}}
propresult99={100: {'3': [1684, 0.15305950651819614, 0.15338982829529355, False], '4': [1684, 0.15305950651819614, 0.15338982829529355, False], '5': [4696, 0.1609986536097673, 0.16086349900093977, False], '6': [4696, 0.1609986536097673, 0.16086349900093977, False], '7': [2348, 0.1875225238215303, 0.1875282817324943, False], '0': [774, 0.22314926304734023, 0.22296821379624676, False], '1': [774, 0.22314926304734023, 0.22296821379624676, False], '2': [387, 0.22870906468002966, 0.22896739747486644, False]}, 101: {'5': [10702, 0.17748281001524663, 0.1777716155350418, False], '6': [10702, 0.17748281001524663, 0.1777716155350418, False], '7': [5351, 0.18779611113873393, 0.18814690573166154, False], '3': [7322, 0.1717184571361787, 0.1719454550768726, False], '4': [7322, 0.1717184571361787, 0.1719454550768726, False], '0': [2424, 0.20651193968635834, 0.2066715740965596, False], '1': [2424, 0.20651193968635834, 0.2066715740965596, False], '2': [1212, 0.07502230498765539, 0.07605039621273203, False]}, 102: {'5': [7598, 0.17030407374507192, 0.17001759307617417, False], '6': [7598, 0.17030407374507192, 0.17001759307617417, False], '7': [3799, 0.18386569740482478, 0.18404925064408206, False], '0': [1712, 0.19466477464911014, 0.19493591814742703, False], '1': [1712, 0.19466477464911014, 0.19493591814742703, False], '2': [856, 0.10041977169075185, 0.10515762445247417, False], '3': [4916, 0.17134885027750846, 0.17158404688237439, False], '4': [4916, 0.17134885027750846, 0.17158404688237439, False]}, 103: {'0/10': [171626, 0.06642608488224394, 0.0664740394811975, False], '0/15': [171626, 0.06642608488224394, 0.0664740394811975, False], '0/20': [171626, 0.06642608488224394, 0.0664740394811975, False], '0/25': [171626, 0.06642608488224394, 0.0664740394811975, False], '0/30': [171626, 0.06642608488224394, 0.0664740394811975, False], '0/35': [171626, 0.06642608488224394, 0.0664740394811975, False], '0/40': [171626, 0.06642608488224394, 0.0664740394811975, False], '1/1': [122590, 0.113677444440819, 0.11369018435435192, False], '1/2': [122590, 0.113677444440819, 0.11369018435435192, False], '1/3': [122590, 0.113677444440819, 0.11369018435435192, False], '1/4': [122590, 0.113677444440819, 0.11369018435435192, False], '1/5': [122590, 0.113677444440819, 0.11369018435435192, False], '2/4': [122590, 0.0954226366016804, 0.09546997960681948, False], '2/6': [122590, 0.0954226366016804, 0.09546997960681948, False], '2/8': [122590, 0.0954226366016804, 0.09546997960681948, False], '2/10': [122590, 0.0954226366016804, 0.09546997960681948, False], '2/12': [122590, 0.0954226366016804, 0.09546997960681948, False], '3/2': [122590, 0.0838121236560894, 0.08377871196671834, False], '3/4': [122590, 0.0838121236560894, 0.08377871196671834, False], '3/6': [122590, 0.0838121236560894, 0.08377871196671834, False], '3/8': [122590, 0.0838121236560894, 0.08377871196671834, False], '3/10': [122590, 0.0838121236560894, 0.08377871196671834, False], '4/1': [73554, 0.09664425113522039, 0.09671331946597057, False], '4/2': [73554, 0.09664425113522039, 0.09671331946597057, False], '4/3': [73554, 0.09664425113522039, 0.09671331946597057, False], '5/1': [73554, 0.14257371207548195, 0.1425873535089866, False], '5/2': [73554, 0.14257371207548195, 0.1425873535089866, False], '5/3': [73554, 0.14257371207548195, 0.1425873535089866, False], '6/15': [196144, 0.07387661290684396, 0.07379847255077904, False], '6/20': [196144, 0.07387661290684396, 0.07379847255077904, False], '6/25': [196144, 0.07387661290684396, 0.07379847255077904, False], '6/30': [196144, 0.07387661290684396, 0.07379847255077904, False], '6/35': [196144, 0.07387661290684396, 0.07379847255077904, False], '6/40': [196144, 0.07387661290684396, 0.07379847255077904, False], '6/45': [196144, 0.07387661290684396, 0.07379847255077904, False], '6/50': [196144, 0.07387661290684396, 0.07379847255077904, False], '7/1': [49036, 0.02913220260624847, 0.029148792723713193, False], '8/1': [49036, 0.02913220260624847, 0.029148792723713193, False], '9/15': [147108, 0.08126811269271554, 0.08119975188297034, False], '9/20': [147108, 0.08126811269271554, 0.08119975188297034, False], '9/25': [147108, 0.08126811269271554, 0.08119975188297034, False], '9/30': [147108, 0.08126811269271554, 0.08119975188297034, False], '9/35': [147108, 0.08126811269271554, 0.08119975188297034, False], '9/40': [147108, 0.08126811269271554, 0.08119975188297034, False], '10/15': [147108, 0.06775120013867363, 0.06777609035538516, False], '10/20': [147108, 0.06775120013867363, 0.06777609035538516, False], '10/25': [147108, 0.06775120013867363, 0.06777609035538516, False], '10/30': [147108, 0.06775120013867363, 0.06777609035538516, False], '10/35': [147108, 0.06775120013867363, 0.06777609035538516, False], '10/40': [147108, 0.06775120013867363, 0.06777609035538516, False], '11/5': [122590, 0.11289396007015255, 0.11285196834978384, False], '11/8': [122590, 0.11289396007015255, 0.11285196834978384, False], '11/10': [122590, 0.11289396007015255, 0.11285196834978384, False], '11/12': [122590, 0.11289396007015255, 0.11285196834978384, False], '11/15': [122590, 0.11289396007015255, 0.11285196834978384, False], '12/1': [98072, 0.1445074226384697, 0.14451759829513008, False], '12/2': [98072, 0.1445074226384697, 0.14451759829513008, False], '12/3': [98072, 0.1445074226384697, 0.14451759829513008, False], '12/4': [98072, 0.1445074226384697, 0.14451759829513008, False], '13/1': [122590, 0.11383604367403538, 0.11385247165347909, False], '13/2': [122590, 0.11383604367403538, 0.11385247165347909, False], '13/3': [122590, 0.11383604367403538, 0.11385247165347909, False], '13/4': [122590, 0.11383604367403538, 0.11385247165347909, False], '13/5': [122590, 0.11383604367403538, 0.11385247165347909, False]}, 104: {'0': [5730, 0.11221714313237346, 0.11223279128097065, False], '1': [5730, 0.14554442697663172, 0.14549094707355775, False], '2': [5730, 0.10792183145668409, 0.1079231236943035, False], '3': [5730, 0.10524843002694588, 0.10539420004660774, False], '4': [5730, 0.16926708647666666, 0.16937210674645908, False], '5': [5730, 0.2203293371041885, 0.22010655550157235, False], '6': [5730, 0.09451165572554973, 0.09452431832539016, False], '7': [11460, 0.023253454749075038, 0.02330601368831317, False], '8': [11460, 0.023253454749075038, 0.02330601368831317, False], '9': [5730, 0.10772525372125656, 0.10773199168122413, False], '10': [5730, 0.09544845179816752, 0.09546354486376062, False], '11': [5730, 0.09612108951136127, 0.09628709582063313, False], '12': [5730, 0.18385194899465976, 0.18408695761946525, False], '13': [5730, 0.1861970240407155, 0.18620069628343597, False]}, 105: {'0': [90180, 0.10757333741226768, 0.10757800978153842, False], '1': [90180, 0.12976523318067198, 0.12975853270401366, False], '2': [90180, 0.11907618268774672, 0.11908434395849841, False], '3': [90180, 0.07858605192142826, 0.0785757645820238, False], '4': [90180, 0.154349807752892, 0.15437913478387771, False], '5': [90180, 0.21636686893976936, 0.21641675481724085, False], '6': [90180, 0.08185765921240852, 0.08182342013401105, True], '7': [180360, 0.01381596434119705, 0.01385626413396171, False], '8': [180360, 0.01381596434119705, 0.01385626413396171, False], '9': [90180, 0.10752664489276224, 0.1075113948940412, False], '10': [90180, 0.07820053337207473, 0.07821374842361924, False], '11': [90180, 0.08112527866837214, 0.081093427013278, False], '12': [90180, 0.1758609364382923, 0.17590995907407941, False], '13': [90180, 0.17566976996743291, 0.17563862493949123, False]}, 106: {'0': [90836, 0.08613761276534965, 0.08616672728255342, False], '1': [90836, 0.10655829297994408, 0.10658585111482312, False], '2': [90836, 0.11649158845362852, 0.11651600091231236, False], '3': [90836, 0.07358979961869963, 0.07359826077620081, False], '4': [90836, 0.1470335220192688, 0.14705411041324012, False], '5': [90836, 0.208768552789033, 0.20877669359582696, False], '6': [90836, 0.06583845418566976, 0.06587631392801525, False], '7': [181672, 0.014048200485034568, 0.014124557493046122, False], '8': [181672, 0.014048200485034568, 0.014124557493046122, False], '9': [90836, 0.08952803704941215, 0.08956219101656954, False], '10': [90836, 0.05900171884907856, 0.059037889121957586, False], '11': [90836, 0.07845271426597937, 0.07847794557549481, False], '12': [90836, 0.17766761017796248, 0.1776769161748948, False], '13': [90836, 0.19359115402237662, 0.19361721166839937, False]}, 107: {'0': [44453, 0.12573281089093843, 0.1256233074904887, True], '1': [44453, 0.17497962275365328, 0.17493477339575414, False], '2': [88906, 0.14395384191916175, 0.14380743178011487, True], '3': [88906, 0.14395384191916175, 0.14380743178011487, True], '4': [133359, 0.14864478212396065, 0.14865503832189714, False], '5': [133359, 0.14864478212396065, 0.14865503832189714, False], '6': [133359, 0.14864478212396065, 0.14865503832189714, False], '7': [44453, 0.1649712297933432, 0.16511032360849706, False], '8': [44453, 0.1316673913885182, 0.13143164522248835, True], '9': [6798, 0.19570293645666445, 0.195085556064917, True], '10': [6798, 0.19570293645666445, 0.195085556064917, True], '11': [6798, 0.19570293645666445, 0.195085556064917, True]}, 108: {'0': [95172, 0.19637380258460346, 0.1963548710286923, False], '1': [95172, 0.19637380258460346, 0.1963548710286923, False], '2': [47586, 0.21460319649397355, 0.2145520628075344, False], '3': [47586, 0.09405782930904208, 0.09406583630486023, False], '4': [47586, 0.22439942332613227, 0.22439206994625926, False], '5': [47586, 0.1982273347569758, 0.1982136737526708, False], '6': [47586, 0.1970454489556607, 0.19703160703801317, False], '7': [47586, 0.23196941645104285, 0.231924928182459, False], '8': [9006, 0.2005961218604261, 0.20060547460771638, False], '9': [9006, 0.2005961218604261, 0.20060547460771638, False], '10': [4503, 0.187225118136727, 0.1873299856174617, False], '11': [4503, 0.23794984350714618, 0.23782336323224718, False]}}

def blend99(l,x,p):
 w,m,s,coef,inter=models99[l]
 if len(x)!=len(m):raise ValueError('Different feature schema')
 z=[max(-4,min(4,(v-u)/scale)) for v,u,scale in zip(x,m,s)]
 logits=[r+sum(v*b for v,b in zip(z,ws)) for ws,r in zip(coef,inter)]
 if l:return (1-w)*p+w*sigmoid(logits[0])
 a=[math.exp(v-max(logits)) for v in logits]
 return [(1-w)*b+w*v/sum(a) for b,v in zip(p,a)]
formcache99={}
def match99(db,c,l,day,h,o,p,neutral=0,cross=0):
 local96.pair99=None;local96.power103=None
 k=108 if l==109 else l
 date=str(day);d=datetime.date.fromisoformat(date).toordinal()
 if not db or date<'2027' or l not in models99:return p
 try:
  mark=db.execute('select count(*),max(id),max(day) from games where league=? and day<?',(k,date)).fetchone()
  key=(date,tuple(mark),c.execute('select count(*) from mlb92 where day<?',(date,)).fetchone()[0] if k==108 else 0)
  stamp,state=formcache99.get(k,(None,None))
  if stamp!=key:
   state=Form99(k);state.power=Power103(k)
   if k<=102:rows=rows91(db,k)
   else:rows=db.execute('select season,day,id,home,away,h,a,source from games where league=? and day<? order by day,home,away,h,a,id',(k,date))
   for season,dt,i,t,v,x,y,raw in rows:
    if dt>=date or x==None or y==None:continue
    if k==108:
     if dt>='2027':continue
     t,v=club92(t),club92(v)
    n,group=flags91(k,season,dt,t,v,raw) if k<=102 else (False,0)
    age=datetime.date.fromisoformat(dt).toordinal()
    state.power.update(age,t,v,x,y,n,group)
    state.update(age,t,v,x,y,box99(db,k,i) if d-age<800 else None,n)
   if k==108:
    for dt,raw in c.execute("select day,body from mlb92 where day>='2027' and day<? order by day,uid",(date,)):
     t,v,x,y,park,bx=json.loads(raw);z=[]
     for team in bx:
      bats=[b[1] for b in team.values() if b[1]];pa=sum(r[7] for r in bats)
      z.append([sum(r[j] for r in bats)/pa for j in (0,2,5,6)]+[None] if pa else None)
     state.power.update(datetime.date.fromisoformat(dt).toordinal(),t,v,x,y)
     state.update(datetime.date.fromisoformat(dt).toordinal(),t,v,x,y,z)
   formcache99[k]=(key,state)
  if not all(state.hist.get(t) for t in (h,o)):return p
  q=blend99(l,state.features(d,h,o,neutral,cross),p)
  local96.pair99=(k,date,h,o,p,q)
  orig=q if reports99[l][5] else p
  try:local96.power103=(k,date,h,o,orig,powerprob103(l,state.power.features(d,h,o,neutral,cross),orig))
  except Exception as exc:log97(exc)
  return orig
 except Exception as ex:log97(ex);return p
def adjust99(l,k,p):
 fit=propsfit99.get(l,{}).get(str(k))
 if not fit:return p
 v=round(p*100)/100
 return v if v in (0,1) else sigmoid(fit[0]+fit[1]*math.log(v/(1-v)))
def summary99(l):
 n,a,b,x,y,active,*_=reports99[l]
 out=f'<h3>Winner model · 2026 comparison</h3><p>{n:,} cases · '+('Updated model in use' if active else 'Original retained')+'</p>'
 out+=table(['Model','Correct','Brier'],[['Previous',f'{a:.2%}',f'{x:.5f}'],['Rating blend',f'{b:.2%}',f'{y:.5f}'],['Tree trial',f'{trees99[l][0]:.2%}',f'{trees99[l][1]:.5f}']])
 out+='<p>New statistical model fitted on games before 2025. Blend chosen in 2025. The 2026 screen for the rating blend requires at least 200 games, no drop in winner accuracy and a Brier gain above 1.96 date-grouped standard errors. Lower Brier is better. These are selection results. Prior model development and archive reconciliation may overlap the test years. The screening thresholds do not correct for all comparisons.</p>'
 if not l:out+='<p>Pooled domestic leagues · goals, draw frequency, margin adjusted for opponent, rest, venue form, shots, corners and prior lineup continuity where available. Same-day games are excluded. Current lineups do not change these probabilities.</p>'
 if l==108:
  n,a,b,x,y,active,*_=reports99[109]
  out+=f'<p>Above uses no starters. With both starters known retrospectively · {n:,} games · {a:.2%} → {b:.2%} · Brier {x:.5f} → {y:.5f} · '+('Updated' if active else 'Original retained')+'</p>'
 if l==103:out+='<p>NBA comparison uses the historical rotation model, with available pregame reports at least 15 minutes old.</p>'
 if l:
  rows=[]
  for k,(n,x,y,ok) in propresult99[l].items():
   label,limit=market97(l,k)
   rows.append([e(label)+' '+str(limit)+'+',f'{n:,}',f'{x:.5f}',f'{y:.5f}','Updated' if ok else 'Kept'])
  out+='<details><summary>Prop calibration · '+str(sum(v[3] for v in propresult99[l].values()))+' updated lines</summary><p>Related thresholds share a test and sample count. A single player can contribute multiple lines. Calibrated on 2025, screened on 2026 using 500+ observations, 25+ dates and a Brier gain over 2.58 date-grouped standard errors.</p>'+table(['Threshold','Group cases','Before','Trial','Decision'],rows)+'</details>'
 return out
def paired99(c,l):
 row=c.execute("select count(*),count(y),avg((p-y)*(p-y)),avg((q-y)*(q-y)) from pairs99 where l=?",(l,)).fetchone()
 n,g,p,q=row
 return f'<p>Forward comparison · {n} final checks · {g} graded'+(f' · previous Brier {p:.5f} · candidate {q:.5f}' if g else '')+'</p>'
def soccergrade99(c,l):
 with closing(storage93()) as hist:
  values=[];selected=[];paired=[]
  pairs={(u,k):(json.loads(p),json.loads(q)) for u,k,p,q in c.execute('select u,k,p,q from soccer103 where l=?',(l,))} if c.execute("select 1 from sqlite_master where name='soccer103'").fetchone() else {}
  saved={(u,k):json.loads(p) for u,k,p in c.execute('select u,k,p from selection102 where l=?',(l,))} if c.execute("select 1 from sqlite_master where name='selection102'").fetchone() else {}
  for uid,h,a,k,p,q in c.execute('select u,h,a,k,p,q from soccer99 where l=?',(l,)):
   row=hist.execute('select x,y,meta from matches where uid=? and l=? and h=? and a=?',(uid,l,h,a)).fetchone()
   if not row or parse83(json.loads(row[2])[2])!=parse83(k):continue
   y=0 if row[0]>row[1] else 1 if row[0]==row[1] else 2
   if (uid,k) in pairs:paired.append([int(v.index(max(v))==y) for v in pairs[uid,k]])
   if (uid,k) in saved:
    a=saved[uid,k];selected.append(int(a.index(max(a))==y))
   values.append([sum((v-int(j==y))**2 for j,v in enumerate(json.loads(dist))) for dist in (p,q)])
 if not values:return '<p>Waiting for completed matches with recorded previews.</p>'
 x,y=map(mean,zip(*values))
 comparison=f'<p>Team strength test · {len(paired)} paired · current {sum(r[0] for r in paired)} correct · trial {sum(r[1] for r in paired)} correct</p>' if paired else ''
 return comparison+(f'<p>Selected forecasts · {sum(selected)} / {len(selected)} correct</p>' if selected else '')+f'<p>First saved previews · {len(values)} graded · previous Brier {x:.5f} · candidate {y:.5f}</p>'

def replay98(c,l,until):
 ratings=Form99(l);powerstate=Power103(0)
 with closing(storage93()) as history,closing(sqlite3.connect('file:atlas.sqlite?mode=ro',uri=True)) as db:boxes=soccerboxes99(c,l,db,history)
 # Process a whole date before updating either team to exclude same-day results.
 games=list(c.execute("select d,h,a,x,y from unified where l=? and d<? order by d,id",(l,until)))
 teams=collections.defaultdict(list);elo=collections.defaultdict(float);base=[44,26,30];goals=[150,120]
 metrics=[0,0,0.,0.];excluded=0
 review=Learn102()
 def predict(d,h,a,cap=False):
  if h==a or min(len(teams[h]),len(teams[a]))<8:return
  day=datetime.date.fromisoformat(d).toordinal()
  if any(day-teams[k][-1][0]>100 or day-teams[k][-8][0]>290 for k in (h,a)):return
  n=sum(base);mean=sum(goals)/(2*n)
  def form(k,side):
   rows=teams[k][-24:];ws=[(.95**j)*(1 if r[3]==side else .65) for j,r in enumerate(reversed(rows))]
   return [sum(w*((min(4,r[i]) if cap else r[i])-goals[r[3] if i==1 else 1-r[3]]/n) for r,w in zip(rows,ws))/(sum(ws)+8) for i in (1,2)]
  u,v=form(h,0),form(a,1);power=max(-.65,min(.65,(elo[h]-elo[a])/500))
  def dist(z):
   z=max(.25,min(4,z));p=[math.exp(-z)]
   for j in range(1,15):p.append(p[-1]*z/j)
   return p
  home=dist(goals[0]/n+.63*(u[0]+v[1])+power*mean*.6)
  away=dist(goals[1]/n+.63*(v[0]+u[1])-power*mean*.6)
  draw=sum(x*y for x,y in zip(home,away));win=sum(x*sum(away[:j]) for j,x in enumerate(home))
  p=[win,draw,1-win-draw]
  if d<'2026' or l not in leagues99:return p
  q=blend99(0,ratings.features(day,h,a)+[p[0]-p[2],p[1],base[1]/sum(base),sum(goals)/sum(base)],p)
  if not cap:predict.pair=(p,q)
  return q if reports99[0][5] else p
 def loss(p,y):return sum((v-int(i==y))**2 for i,v in enumerate(p))
 for d,block in itertools.groupby(games,key=lambda r:r[0]):
  rows=[(key94(h),key94(a),x,y) for _,h,a,x,y in block if isinstance(x,int) and isinstance(y,int) and min(x,y)>=0]
  counts=collections.Counter(t for h,a,x,y in rows for t in (h,a))
  updates=[]
  for h,a,x,y in rows:
   if not h or not a or max(counts[h],counts[a])>1:continue
   result=0 if x>y else 1 if x==y else 2
   if d>='2025-01-01':
    p=predict(d,h,a)
    if p:
     if d>='2026':
      alt=predict(d,h,a,True)
      t=review.days['Result'].setdefault(datetime.date.fromisoformat(d).toordinal(),[0,0.,0,0,0])
      t[0]+=1;t[1]+=loss(p,result)-loss(alt,result);t[2]+=int(p.index(max(p))==result);t[3]+=int(alt.index(max(alt))==result);t[4]+=1
     metrics[0]+=1;metrics[1]+=int(p.index(max(p))==result);metrics[2]+=loss(p,result);metrics[3]+=loss([v/sum(base) for v in base],result)
    else:excluded+=1
   updates.append((h,a,x,y,result))
  for h,a,x,y,r in updates:
   delta=23*(1-r/2-sigmoid((elo[h]-elo[a]+55)/174))
   elo[h]+=delta;elo[a]-=delta;base[r]+=1;goals[0]+=x;goals[1]+=y
   day=datetime.date.fromisoformat(d).toordinal()
   powerstate.update(day,h,a,x,y)
   ratings.update(day,h,a,x,y,boxes.get((d,h,a)))
   teams[h].append((day,x,y,0));teams[a].append((day,y,x,1))
 predict.power=powerstate
 predict.review=review.test('Result',datetime.date.fromisoformat(until).toordinal())
 return metrics,excluded,predict,teams
def profile98(c,l):
 rows=list(c.execute('select d,xi,players,mins,xg from unified where l=? order by d',(l,)))
 if not rows:return (0,'—','—',0,0,0,0)
 return len(rows),rows[0][0],rows[-1][0],*map(sum,zip(*(r[1:] for r in rows)))
def soccerlab98(c,q):
 raw=q.get('soccer98','all')
 out='<a href="?soccer93=all">Soccer Data</a> · <a href="?joined94=all">Combined archive</a> · <a href="?soccer98=all">All leagues</a><h1>Soccer Lab</h1>'
 state=dict(c.execute('select k,v from status'))
 out+='<p>'+e('Collecting while Atlas is open' if flag93.exists() else 'Collection paused · open Soccer Data to start')+' · '+e(state.get('progress','Waiting for first archive build'))+'</p>'
 out+='<p>Starting XIs require 11 starter flags per side. Minutes and full player stats are separate checks. Coverage is measured against saved games only.</p>'
 if raw.isdigit() and len(raw)<=2 and int(raw)<76:
  l=int(raw);out+='<h2>'+e(names93[l])+'</h2>'
  out+=f'<p><a href="?joined94={l}">Matches and conflicts</a> · <a href="?soccer93={l}">Sources and gaps</a></p>'
  rows=c.execute("select substr(d,1,4),count(*),sum(xi),sum(mins),sum(players),sum(xg) from unified where l=? group by 1 order by 1 desc",(l,))
  out+=table(['Year','Games','Both XIs','Minutes','Full stats','xG'],list(rows))
  if l in leagues99:out+='<details><summary>Across 27 leagues · 2026 model comparison</summary>'+summary99(0)+'</details>'+soccergrade99(c,l)
  if l not in domestic98:return out+'<p>Archive only. The first model excludes cups and competitions needing separate format checks.</p>'
  (n,hit,loss,ref),excluded,predict,teams=replay98(c,l,str(today83()))
  ok,g,days,gain,a,b,total=predict.review
  if total:
   out+=f'<h3>Extreme score check</h3><p>Last 365 days from 2026 onward · {g} games across {days} match dates. Capping goals at four per side in recent form only. Original {a/total:.1%} correct · capped {b/total:.1%} · Brier gain {gain:+.5f}. Preview uses '+('capped form' if ok else 'original form')+'.</p>'
  out+='<h3>Home / draw / away · local historical test</h3>'
  out+=f'<p>{n:,} tested · {excluded:,} skipped for short or stale histories</p>'
  if n:
   out+=f'<div class="numbers100"><div><small>Correct</small>{hit/n:.1%}</div><div><small>Model Brier</small>{loss/n:.4f}</div><div><small>League average</small>{ref/n:.4f}</div></div><p>Lower Brier scores are better.</p>'
  out+='<p>2025 uses the original model. From 2026, eligible leagues use the selected blend. Only earlier dates supply form. Results reflect the archived score. Team matching uses the current index. Historical lineups and later injury news are excluded.</p>'
  if n<200 or loss>=ref:return out+'<p>Preview withheld until there are 200 tests and the model beats league frequencies.</p>'
  upcoming=[];seen=set();aliases98=None
  for uid,k,h,a,stamp,body in c.execute('select uid,kickoff,h,a,stamp,body from previews where l=? order by stamp desc',(l,)):
   if uid in seen:continue
   seen.add(uid);tip=parse83(k)
   if not 0<(tip-utc83()).total_seconds()<86400 or (utc83()-parse83(stamp)).total_seconds()>21600:continue
   # Use canonical IDs only when the ESPN name consistently maps to one archive club.
   if aliases98 is None:
    mapped=collections.defaultdict(collections.Counter)
    with closing(storage93()) as hist:
     originals={u:(home,away) for u,home,away in hist.execute('select uid,h,a from matches where l=?',(l,))}
    for home,away,rawrefs in c.execute('select h,a,refs from unified where l=? and d<?',(l,str(today83()))):
     uid0=json.loads(rawrefs).get('ESPN')
     if uid0 in originals:
      for orig,canon in zip(originals[uid0],(home,away)):mapped[key94(orig)][key94(canon)]+=1
    aliases98={u:next(iter(v)) for u,v in mapped.items() if len(v)==1 and sum(v.values())>=3}
   def resolve98(n):
    x=key94(n);choices=mapped.get(x,{})
    if len(choices)>1 or (x in teams and choices and x not in choices):return ''
    return aliases98.get(x,x)
   p=predict(str(tip.astimezone(east83).date()),resolve98(h),resolve98(a))
   if p and ok:
    p=predict(str(tip.astimezone(east83).date()),resolve98(h),resolve98(a),True)
   if p and hasattr(predict,'pair') and utc83()<tip:
    try:
     with c:
      c.execute('begin immediate')
      recorded=utc83()
      if recorded<tip:
       c.execute("insert or ignore into soccer99 values(?,?,?,?,?,?,?,?)",(l,uid,h,a,k,recorded.isoformat(),*map(json.dumps,predict.pair)))
       c.execute("create table if not exists selection102(l,u,k,stamp,model,p,primary key(l,u,k))")
       c.execute("insert or ignore into selection102 values(?,?,?,?,?,?)",(l,uid,k,recorded.isoformat(),int(ok),json.dumps(p)))
       if l in monitor.benchmarks:
        c.execute("create table if not exists soccer103(l,u,k,stamp,p,q,primary key(l,u,k))")
        trial=powerprob103(0,predict.power.features(tip.astimezone(east83).date().toordinal(),resolve98(h),resolve98(a)),p)
        c.execute("insert or ignore into soccer103 values(?,?,?,?,?,?)",(l,uid,k,recorded.isoformat(),json.dumps(p),json.dumps(trial)))
    except sqlite3.Error as ex:log97(ex)
   z=json.loads(body);xi=sum(len(z.get(t+' XI',[]))==11 for t in ('home','away'))
   upcoming.append([e(labclock(k)),e(h+' – '+a),*([f'{v:.1%}' for v in p] if p else ['Insufficient history','—','—']),str(xi)+'/2'])
  out+='<h3>Experimental previews</h3><p>The first eligible preview viewed or scanned is saved for grading. Current XIs are context only. Forecasts are experimental.</p>'
  return out+(table(['Start','Match','Home','Draw','Away','XIs'],upcoming) if upcoming else '<p>No recent pregame snapshot for the next 24 hours.</p>')
 issues=dict(c.execute('select l,count(*) from review group by l'))
 rows=[]
 for l,name in enumerate(names93):
  n,first,last,xi,players,mins,xg=profile98(c,l)
  label='No matches' if not n else 'Archive only' if l not in domestic98 else 'Short history' if n<200 else 'Open replay'
  rows.append([f'<a href="?soccer98={l}">{e(name)}</a>',label,n,e(last),n-xi,n-mins,n-players,n-xg,issues.get(l,0)])
 return out+'<p>Select a league for year-by-year coverage and available tests. Missing counts below refer to matches, not players. Review items are kept separate.</p>'+table(['Competition','Mode','Games','Latest','Missing XIs','Missing minutes','Missing full stats','Missing xG','Review'],rows)

def panel94(db,q):
 with closing(open94()) as c:
  status=dict(c.execute('select k,v from status'))
  out='<a href="?soccer98=all">Soccer Lab</a> · <a href="?soccer93=all">Soccer Data</a> · <a href="?joined94=all">All competitions</a><h1>Combined archive</h1><p>'+e(' · '.join(str(status[k]) for k in ['progress','archive','preview','failure'] if status.get(k)) or 'Enable collection in Soccer Data to build the index')+'</p>'
  out+='<p>'+e(' · '.join(k+' '+str(status.get(k,'Pending')) for k in ('xG','Checks','Seasons','lineups98')))+'</p>'
  if q.get('id94'):return out+view94(db,c,q['id94'])
  pick=q.get('joined94','all')
  if pick.isdigit() and int(pick)<76:
   l=int(pick);out+='<h2>'+e(names93[l])+'</h2>'
   out+=seasonpanel95(c,l,q)
   issues=c.execute('select d,h,a,x,y,src,reason from review where l=? order by d desc limit 100',(l,))
   out+='<details><summary>Review · latest 100 exceptions</summary>'+table(['Day','Home','Away','H','A','Source','Reason'],[[e(v) for v in row] for row in issues])+'</details>'
   for stamp,k,h,a,body in c.execute('select stamp,kickoff,h,a,body from previews where l=? and kickoff>? order by kickoff,stamp desc limit 15',(l,utc83().strftime('%Y-%m-%dT%H:%MZ'))):
    out+='<details><summary>'+e(h+' – '+a+' · captured '+stamp[:16]+' UTC')+'</summary><p>'+e(json.dumps(json.loads(body),ensure_ascii=False)[:3000])+'</p></details>'
   offset=int(q['offset']) if re.fullmatch('[0-9]{1,6}',q.get('offset','')) else 0
   games=list(c.execute('select id,d,h,a,x,y,refs from unified where l=? order by d desc,id limit 101 offset ?',(l,offset)))
   out+=table(['Date','Match','Result','Sources'],[[e(d),'<a href="?'+e(urlencode(dict(joined94=l,id94=k)))+'">'+e(h+' – '+a)+'</a>',e(str(x)+'–'+str(y)),e(' · '.join(json.loads(r)))] for k,d,h,a,x,y,r in games[:100]])
   if len(games)>100:out+=f'<a href="?joined94={l}&amp;offset={offset+100}">Older games</a>'
   return out
  counts={l:r for l,*r in c.execute("""select l,count(*),sum(refs like '%"Atlas"%'),sum(refs like '%,"%' or refs like '%, "%'),sum(core),sum(xi),sum(players),sum(xg),sum(mins),sum(referee) from unified group by l""")}
  seasoncounts=dict(c.execute('select l,count(*) from totals95 group by l'))
  ver=dict(c.execute("select l,count(*) from unified where refs like '%Check%' group by l"))
  held=dict(c.execute('select l,count(*) from review group by l'))
  out+='<p>2021 onward · Atlas takes priority. Linked reports count once. Unresolved records are excluded. Counts measure available fields, not verified schedule completeness. Minutes require 11 players on each side. Matching player names are grouped for display only.</p>'
  return out+table(['Competition','Games','Atlas','Linked','Core','XIs','Players','xG','Minutes','Referee','Score checks','Player-season rows','Review'],[[f'<a href="?joined94={i}">{e(n)}</a>',*counts.get(i,['—']*9),ver.get(i,0),seasoncounts.get(i,0),held.get(i,0)] for i,n in enumerate(names93)])+'<p>Historical sources via Kaggle · Understat (mexwell), football-datasets (xfkzujqjvx97n), match results (archangel0x01). Player-season rows count only supplied records with appearances, never individual games. TM · David Cariboo / Transfermarkt player scores via Kaggle. ESPN pregame snapshots preserve only supplied fields. StatsBomb Open Data and Football-Data.co.uk remain separately attributed.</p>'

def ref98(c,l,y):
 code=monitor.benchmarks[l];rows=[]
 for (d,h,a),(x,v,r) in monitor.reference_rows(monitor.get_reference(code,y),code,y).items():
  sides=[]
  for side in 'HA':
   stats={}
   for col,label in [('S','Shots'),('ST','On target'),('F','Fouls'),('C','Corners'),('Y','Yellow'),('R','Red'),('xG','xG')]:
    val=r.get(side+col)
    if usable94(val):stats[label]=val
   sides.append([stats,None,{}])
  uid='|'.join((code,d,h,a))
  rows.append((uid,l,d,str(y),h,a,x,v,'[]',zlib.compress(json.dumps([sides]).encode()),int(all('xG' in s[0] for s in sides))))
 with c:
  c.executemany('''insert into matches(uid,l,d,yr,h,a,x,y,meta,body,xg,retry) values(?,?,?,?,?,?,?,?,?,?,?,1e12)
   on conflict(uid) do update set body=excluded.body,xg=excluded.xg where matches.x=excluded.x and matches.y=excluded.y and matches.l=excluded.l''',rows)
 return len(rows)
def fill98():
 while True:
  if not flag93.exists() or monitor.pause.is_set():time.sleep(10);continue
  delay=1800
  try:
   with closing(storage93()) as c,closing(sqlite3.connect('file:atlas.sqlite?mode=ro',uri=True)) as db:
    state=dict(c.execute('select k,v from status'));todo=[]
    for l in monitor.benchmarks:
     old=monitor.audit_files(db,l)
     for y in range(2026,2020,-1):
      key=f'fixture98-{l}-{y}'
      if float(state.get(key,0))>time.time():continue
      record=old.get(f'{y}-{(y+1)%100:02}',('',{}))[1]
      if y<2026 and record.get('matched',0)>0 and record.get('total')==record['matched']:continue
      todo.append((y,l,key))
    if todo:
     y,l,key=max(todo,key=lambda t:(t[0],t[1]==1,-t[1]))
     if shutil.disk_usage('.').free<3*1024**3:raise ValueError('Low disk space')
     try:
      n=ref98(c,l,y);msg=f'{names93[l]} · {y} · {n} source results checked'
      expiry=86400 if y==2026 else 365*86400;delay=4
      with c:c.execute('delete from status where k=?',('err'+key,))
     except Exception as ex:
      msg=names93[l]+' · '+str(y)+' · '+str(ex)[:85];expiry=21600;delay=900 if getattr(ex,'code',0) in (403,429) else 15
      with c:c.execute('insert or replace into status values(?,?)',('err'+key,msg))
     with c:c.executemany('insert or replace into status values(?,?)',[(key,str(time.time()+expiry)),('recent98',msg)])
     if delay==4:
      with closing(open94()) as index,index:index.execute("insert or replace into status values('dirty98',?)",(time.time(),))
  except Exception as ex:log97(ex);delay=300
  for _ in range(delay):
   if not flag93.exists() or monitor.pause.is_set():break
   time.sleep(1)

def run93():
 with closing(storage93()) as c,ThreadPoolExecutor(3) as pool:
  while True:
   if not flag93.exists() or monitor.pause.is_set():time.sleep(3);continue
   try:
    if shutil.disk_usage('.').free<3*1024**3:raise ValueError('Paused · less than 3 GB free')
    state=dict(c.execute('select k,v from status'))
    jobs=[(k,lambda l=l,k=k:extra93(c,l,k)) for l,k in [(30,'POL'),(33,'SWZ'),(29,'DNK'),(36,'NOR'),(42,'USA'),(45,'MEX'),(49,'BRA'),(52,'ARG')] if state.get(k)!=str(today83())]
    jobs+=[('sb'+str(b)+'-'+str(y),lambda l=l,b=b,y=y:addsb93(c,l,b,y)) for l,b,y in seasons93 if 'sb'+str(b)+'-'+str(y) not in state]
    for k,fn in jobs:
     if float(state.get('next'+k,0))>time.time():continue
     try:
      fn()
      with c:c.execute('delete from status where k=?',('err'+k,))
     except Exception as ex:
      with c:c.executemany('insert or replace into status values(?,?)',[('next'+k,str(time.time()+21600)),('err'+k,str(ex)[:90])])
     break
    if not state.get('shot94'):
     with c:
      c.execute("update matches set retry=0 where uid like 'sb%' and body is not null")
      c.execute("insert or replace into status values('shot94','1')")
    delay=batch93(c,pool)
   except Exception as ex:
    delay=600
    with c:c.execute('insert or replace into status values("last",?)',('Retry pending · '+str(ex)[:130],))
   for _ in range(delay):
    if not flag93.exists():break
    time.sleep(1)

def soccer93(db,q,action):
 active=flag93.exists()
 out='<small>Soccer · 2021 onward</small><h1>Data coverage</h1><p><a href="?joined94=all">Combined archive &amp; exceptions</a> · Includes your existing Atlas games. While enabled, the weekly player and lineup refresh downloads about 650 MB. Additional historical sources and match reports use more data.</p>'+action('pause93' if active else 'start93','Pause after batch' if active else 'Start or resume collection')+' <a href="?soccer93=all">Refresh overview</a> <a href="?quality=all">Existing archive &amp; repairs</a>'
 with closing(storage93()) as c:
  state=dict(c.execute('select k,v from status'))
  out+='<p><a href="?soccer98=all">Soccer Lab</a> · '+e(state.get('recent98','Fixture check pending'))+'</p>'
  n=c.execute('select count(*) from days').fetchone()[0]
  count,reports,errors,pending=c.execute('select count(*),count(body),count(error),sum(body is null and retry<1e12) from matches').fetchone()
  out+='<p>'+('Enabled while Atlas is running' if active else 'Paused')+' · '+e(state.get('last','No batches yet'))+f'</p><p>{n:,} of {(today83()-datetime.date(2021,1,1)).days+1:,} ESPN dates scanned · {reports:,} reports saved · {pending or 0:,} queued including {errors:,} errors · {sum(k.startswith("bad") for k in state)} dates to retry</p>'
  for k,v in state.items():
   if k.startswith('err'):out+='<p>'+e(k[3:])+' · '+e(v)+'</p>'
  out+='<p>Counts are separate by source. One match can appear in several sources. A scanned date does not guarantee a complete schedule. The collector saves to soccer-history.sqlite and resumes across launches. It pauses below 3 GB free. A full run can take days and use several GB.</p>'
  if q.get('match93'):
   hit=c.execute('select d,h,a,x,y,body,uid from matches where uid=?',(q['match93'],)).fetchone()
   if not hit:return out+'Report unavailable'
   d,h,a,x,y,body,uid=hit
   out+=f'<h2>{e(d)} · {e(h)} {x}–{y} {e(a)}</h2>'
   if not body:return out+'No detail report'
   for club,(stats,formation,people) in zip((h,a),json.loads(zlib.decompress(body))[0]):
    out+='<h3>'+e(club)+' · '+e(formation)+'</h3><p>'+e(' · '.join(str(k)+' '+str(v) for k,v in stats.items()))+'</p>'
    out+=table(['Player','Starter','Position','Reported metrics'],[[e(name),'Yes' if starter else 'No',e(pos),e(' · '.join(str(k)+' '+str(v) for k,v in z.items()))] for name,starter,pos,z in people.values()])
   return out
  pick=q.get('soccer93','all')
  if pick.isdigit() and int(pick)<76:
   l=int(pick);out+='<h2>'+e(names93[l])+f'</h2><a href="?quality={l}">Inspect local seasons</a>'
   check=collections.Counter()
   def present(z,k):
    try:return math.isfinite(float(z[k])) and float(z[k])>=0
    except (KeyError,TypeError,ValueError):return False
   for gid,d in db.execute("select id,date(day) from games where league=? and (day>='2021-01-01' or date(day) is null)",(l,)):
    check['Stored']+=1
    if not d:check['Undated']+=1;continue
    teams={s:json.loads(z) for s,z in db.execute('select side,stats from team_stats where game=?',(gid,))}
    players={'H':{},'A':{}}
    for side,pid,name,z in db.execute('select side,player_id,name,stats from player_stats where game=?',(gid,)):
     if side in players:players[side][pid or name]=json.loads(z)
    for title,keys in [('Core stats',['Shots','On target','Possession %','Corners']),('xG',['xG'])]:
     check[title]+=int(all(present(teams.get(s,{}),key) for key in keys for s in players))
    check['Starting XIs']+=int(all(sum(str(z.get('Starter')).lower() in ('true','1','yes') for z in side.values())==11 for side in players.values()))
    for title,keys in [('Player stats',['Goals','Assists','Shots','SOT']),('Minutes',['Minutes'])]:
     check[title]+=int(all(sum(all(present(z,k) for k in keys) and (title!='Minutes' or float(z['Minutes'])>0) for z in side.values())>=11 for side in players.values()))
   cols=['Stored','Undated','Core stats','Starting XIs','Player stats','Minutes','xG']
   out+='<h3>Local archive · dated games from 2021 plus undated records</h3>'+table(cols,[[check[k] for k in cols]])+'<h3>Separate source records</h3>'
   out+=table(['Source','Season','Fixtures','Core stats','Starting XIs','Player stats','xG','First','Latest'],[[e(k),e(y),*row] for k,y,*row in c.execute("""select case when uid like 'sb%' then 'StatsBomb' when uid like '%|%' then 'Football-Data' else 'ESPN' end,yr,count(*),sum(team),sum(lineup),sum(players),sum(xg),min(d),max(d) from matches where l=? group by 1,2 order by 2 desc""",(l,))])
   out+='<h3>Latest 100 records</h3>'+table(['Date','Game','Final','Detail'],[[e(d),e(h)+' – '+e(a),f'{x}–{y}',f'<a href="?soccer93={l}&amp;match93={e(u)}">Open report</a>' if saved else e(err or ('Result only' if '|' in u else 'Queued'))] for u,d,h,a,x,y,saved,err in c.execute('select uid,d,h,a,x,y,body is not null,error from matches where l=? order by d desc limit 100',(l,))])
   return out
  local={l:(n,dated) for l,n,dated in db.execute("select league,count(*),count(date(day)) from games where league between 0 and 75 and (day>='2021-01-01' or date(day) is null) group by league")}
  rows=[];feeds={l for l,_ in ids93.values()}
  data={(l,k):r for l,k,*r in c.execute("""select l,case when uid like 'sb%' then 'sb' when uid like '%|%' then 'fd' else 'espn' end,count(*),sum(team),sum(lineup),sum(players),sum(xg) from matches group by 1,2""")}
  out+='<p>Core stats require shots, shots on target, corners and possession for both teams. Player stats require 11 lines per side with goals, assists and both shot counts. Starting XIs require exactly 11 starters each. Missing metrics stay unknown.</p>'
  for l,name in enumerate(names93):
   n,dated=local.get(l,(0,0));stats=data.get((l,'espn'))
   counts=stats[:4] if stats else ['Awaiting' if l in feeds else 'No feed','—','—','—']
   rows.append([f'<a href="?soccer93={l}">{e(name)}</a>',str(n)+(f' · {n-dated} undated' if n!=dated else ''),*counts,data.get((l,'sb'),['—'])[-1],data.get((l,'fd'),['—'])[0]])
  return out+table(['Competition','Local','ESPN games','Core stats','Starting XIs','Player stats','StatsBomb xG','Extra results'],rows)+'<p>ESPN · StatsBomb Open Data (selected seasons) · Football-Data.co.uk (Poland and Switzerland). Existing local stats including xG remain under archive &amp; repairs.</p>'

def loop92():
 while True:
  if not off83.exists() and not monitor.pause.is_set():
   try:
    with closing(store83()) as c,closing(sqlite3.connect('file:atlas.sqlite?mode=ro',uri=True,timeout=15)) as db:
     try:msg=cycle92(db,c,today83())
     except Exception as ex:msg='MLB check failed · '+str(ex)[:120]
     with c:c.execute('insert or replace into checks89 values(108,?,?)',(utc83().isoformat(),msg))
   except Exception as ex:
    with open('mlb-monitor.log','a') as f:f.write(str(ex)[:200]+'\n')
  time.sleep(600)

def lab92(db,c):
 def label(k):
  title,n,_=limits92[k];return f'{title} {n}+'
 count,last=db.execute('select count(*),max(day) from games where league=108').fetchone()
 check=c.execute('select stamp,message from checks89 where league=108').fetchone()
 out=f'<small>Baseball · Pregame</small><h1>MLB Lab</h1><a href="?l=108">Archive &amp; sync</a><p>{count:,} archived games through {e(last)} · '+(e(check[1])+' · '+e(check[0][:16])+' UTC' if check else 'Awaiting schedule check')+'</p>'
 if off83.exists():out+='<p>Automatic checks disabled</p>'
 out+=f'<h2>{today83()} · Regular season &amp; playoffs</h2>'
 rows=list(c.execute('select h,o,start,stamp,raw,result from forecasts89 where league=108 and day=? order by start',(str(today83()),)))
 if not rows:out+='<p>No pregame forecasts saved today.</p>'
 for h,o,start,stamp,raw,result in rows:
  r=json.loads(raw);p,m,t=r['team']
  out+=f'<h3>{e(o)} at {e(h)} · Game {r["number"]} · {e(start[:16])} UTC</h3><p>Win probability · {e(o)} {1-p:.1%} · {e(h)} {p:.1%}<br>Projected runs · {e(o)} {(t-m)/2:.1f} · {e(h)} {(t+m)/2:.1f} · Total {t:.1f}</p>'
  out+=('<p>Both probable pitchers supplied' if r['full'] else '<p>Baseline winner forecast · pitcher information incomplete')+f' · {e(r["park"])} · Weather for context only · {e(r["weather"] or "unavailable")}<br>Saved {e(stamp[:16])} UTC · '+('Graded' if result else 'Awaiting result')+'</p>'
  for j,club in enumerate([h,o]):
   out+=f'<details><summary>{e(club)} · {e(r["starters"][j])} · '+('Listed lineup' if r['lineups'][j] else 'Recent hitters only')+f'</summary><p>Estimated relief outs over three days · {r["bull"][j]}</p>'
   for side,pid,name,pitch,n,rates in r['players']:
    if j==side:out+=f'<p><b>{e(name)}</b> · {n} prior '+('starts' if pitch else 'appearances')+'<br>'+' · '.join(f'{label(k)} {q:.0%}' for k,q in rates)+'</p>'
   out+='</details>'
 out+='<p>Hitter probabilities assume a plate appearance. Pitcher probabilities assume a start. Recent hitters can include players who are unavailable. Listed lineups filter eligible hitters. Team forecasts use prior days, with no same-day results.</p>'
 grades=[json.loads(x) for x, in c.execute('select result from forecasts89 where league=108 and result is not null')]
 out+=f'<h2>Forward results · {len(grades):,} games</h2>'
 if grades:
  for full in (True,False):
   a=[g for g in grades if g[6]==full]
   if a:out+=('<p>Both pitchers listed' if full else '<p>Incomplete pitchers')+f' · {len(a)} games · winners {sum(g[0] for g in a)/len(a):.2%} · Brier {sum(g[1] for g in a)/len(a):.4f} · total runs error {sum(g[3] for g in a)/len(a):.2f}</p>'
  out+=f'<p>{sum(g[5] for g in grades)} player forecasts excluded for no appearance or no start.</p>'
 out+='<details><summary>Historical comparison · 2025–26</summary><p>Fitted through 2024. These later games helped select models and are not an independent final test. Known pitcher tests supply actual starters. Announcement times are unavailable. Lower Brier scores and lower average absolute run errors are better.</p>'
 for i,m in enumerate(models92[0]):
  out+=('Actual starters' if i else 'Unknown starters')+f' · {m[1]} games · winner accuracy {m[4]:.2%} → {m[5]:.2%}<br>'
 out+='<table><tr><th>Target</th><th>Sample</th><th>Base</th><th>Candidate</th><th>Selected</th></tr>'
 for k,variants in enumerate(models92):
  for i,(w,n,b,v,*_) in enumerate(variants):
   title=['Win','Margin error','Total error'][k] if k<3 else label(k-3)
   if len(variants)>1:title+=' · '+('starter known' if i else 'unknown')
   out+=f'<tr><td>{title}</td><td>{n:,}</td><td>{b:.4f}</td><td>{v:.4f}</td><td>'+('Candidate' if w else 'Base')+'</td></tr>'
 out+='</table></details><details><summary>Forward player results · Brier score</summary>'
 for k in range(12):
  a=[v for g in grades for v in g[4].get(str(k),[])]
  out+=f'<p>{label(k)} · {len(a):,} graded'+(f' · {sum(a)/len(a):.4f}' if a else '')+'</p>'
 return out+'</details><p>MLB Stats API · Chadwick Register. The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".</p>'

def loop91():
 while True:
  if not off83.exists() and not monitor.pause.is_set():
   for college in (False,True):
    try:
     with closing(store83()) as c,closing(sqlite3.connect('file:atlas.sqlite?mode=ro',uri=True,timeout=12)) as db:poll91(db,c,today83(),college)
    except Exception as ex:
     with open('football-monitor.log','a') as f:f.write(str(utc83())+' '+str(ex)[:150]+'\n')
  time.sleep(900)
def lab91(db,c,l):
 label=lambda j:limits91[j][0]+' '+str(limits91[j][1])+'+'
 out='<small>Football Lab · Pregame</small><h1>'+leagues91[l]+'</h1><div class="row">'+''.join(f'<a href="?football91={k}">{v}</a>' for k,v in leagues91.items())+f'<a href="?l={l}">Archive and sync</a></div>'
 day=str(today83());row=c.execute('select stamp,message from checks89 where league=?',(l,)).fetchone()
 count,latest=db.execute('select count(*),max(day) from games where league=?',(l,)).fetchone()
 out+=f'<p>{count:,} archived · through {e(latest)} · '+('Automatic checks paused' if off83.exists() else e(row[1])+' · '+e(row[0][:16])+' UTC' if row else 'Awaiting schedule check')+'</p>'
 if l!=100:out+='<p>FBS includes crossover games once. FCS covers games between two FCS teams. Each division uses its own ratings and player histories.</p>'
 if l==102 and count<3968:out+='<p>Archive below replay count. Use Sync football to import additional FCS results. Some games lack player data.</p>'
 out+='<p>Checks every 15 minutes while automatic monitoring runs. First pregame forecast is locked. Player estimates assume recorded offensive involvement. Inactive players and missing records are excluded from grading. Injuries and starters are unconfirmed.</p>'
 games=list(c.execute('select h,o,start,stamp,raw from forecasts89 where league=? and day=? order by start',(l,day)))
 out+=f'<h2>{day} · {len(games)} saved matchups</h2>'
 if not games:out+='<p>No eligible forecasts saved today. Only games with a known kickoff and usable history qualify.</p>'
 for h,o,start,stamp,raw in games:
  (p,m,t),players,neutral,cross,q=json.loads(raw)
  out+=f'<article><small>{e(labclock(start))} · Saved {e(labclock(stamp))}'+(' · Neutral site' if neutral else '')+(' · FBS vs FCS' if cross else '')+f'</small><h3>{e(o)} at {e(h)}</h3>'
  out+=table(['Team','Win estimate','Projected points'],[[e(o),f'{1-p:.1%}',f'{(t-m)/2:.1f}'],[e(h),f'{p:.1%}',f'{(t+m)/2:.1f}']])+f'<p>Home margin {m:+.1f} · Total {t:.1f} · Independent estimates</p>'
  for side,team in [('H',h),('A',o)]:
   rows=[[e(n),cnt,' · '.join(f'{label(j)} {v:.1%}' for j,v in ps)] for k,pid,n,cnt,ps in players if k==side]
   out+='<details><summary>'+e(team)+f' · {len(rows)} players</summary>'+(table(['Player','Games','Threshold estimates'],rows) if rows else 'Insufficient recent records')+'</details>'
  out+='</article>'
 finals=[json.loads(v) for v, in c.execute('select result from forecasts89 where league=? and result is not null',(l,))]
 settled=[v for v in finals if v[0]!=None]
 pending=c.execute('select count(*) from forecasts89 where league=? and day<? and result is null',(l,day)).fetchone()[0]
 out+=f'<h2>Forward results · {len(finals)} finals</h2><p>{pending} earlier games awaiting archive matches. Ties excluded from winner metrics.</p>'
 if settled:out+=f'<p>Winner accuracy {mean(v[0] for v in settled):.1%} · Active Brier {mean(v[1] for v in settled):.4f} · Fitted Brier {mean(v[2] for v in settled):.4f}</p>'
 if finals:
  out+=f'<p>Absolute error · margin {mean(v[3] for v in finals):.2f} · total {mean(v[4] for v in finals):.2f} · {sum(v[6] for v in finals)} player records excluded</p>'
  rows=[]
  for j in range(len(limits91)):
   vals=[v for r in finals for v in r[5].get(str(j),[])]
   if vals:rows.append([label(j),len(vals),f'{mean(vals):.5f}'])
  if rows:out+=table(['Target','Graded','Brier'],rows)
 models=weights91[l];w=models[0]
 out+=f'<h2>Historical comparison</h2><p>2021–23 training · 2024 validation · refitted through 2024. The 2025 and 2026 seasons through Dec 30 informed selection. On {w[1]:,} decisive games the baseline picked {w[4]:.2%} correctly and the fitted model picked {w[5]:.2%}.</p>'
 out+='<details><summary>All 11 categories and active models</summary><p>Lower is better. Margin and total use mean absolute error in points. Other rows use Brier probability error. Changes require improvement on validation and a gain above two date-grouped standard errors on the later seasons. Player rows require three prior offensive appearances, recent involvement and sufficient workload.</p>'
 return out+table(['Category','Sample','Baseline','Fitted','Active'],[[k,f'{v[1]:,}',f'{v[2]:.4f}',f'{v[3]:.4f}','Fitted' if v[0] else 'Baseline'] for k,v in zip(['Winner','Margin','Total']+[label(j) for j in range(8)],models)])+'</details>'

def loop89():
 while True:
  if not off83.exists() and not monitor.pause.is_set():
   try:
    with closing(store83()) as c:capture89(c)
   except Exception as ex:
    with open('nba-performance.log','a') as f:f.write(str(utc83())+' live '+str(ex)[:120]+'\n')
   for l in (*labs89,107):
    if monitor.pause.is_set() or off83.exists():break
    try:
     with closing(store83()) as c,closing(sqlite3.connect('file:atlas.sqlite?mode=ro',uri=True,timeout=10)) as db:
      try:msg=cycle90(db,c,today83()) if l==107 else cycle89(db,c,l,today83())
      except Exception as exc:msg='Check failed · '+str(exc)[:120]
      with c:c.execute('insert or replace into checks89 values(?,?,?)',(l,utc83().isoformat(),msg))
    except Exception as exc:
     with open('nba-performance.log','a') as f:f.write(str(utc83())+' basketball '+str(exc)[:120]+'\n')
  time.sleep(300)
def capture89(c):
 active=list(c.execute("select s.uid from slate83 s join trial85 t using(uid) where s.state='in' and s.day>=? and t.result is null",(str(today83()-datetime.timedelta(days=1)),)))
 if not active:return
 failures=0
 for uid, in active:
  if monitor.pause.is_set() or off83.exists():return
  try:
   page=live85(c,uid)
   if 'First live view' not in page:failures+=1
  except Exception:failures+=1
 with c:c.execute('insert or replace into checks89 values(?,?,?)',(103,utc83().isoformat(),f'{len(active)-failures} fresh feeds · {failures} unavailable or stale'))

windows90={104: [['1', '263', '665', '64.51%', '0.21984'], ['2', '524', '665', '64.06%', '0.22174'], ['4', '974', '665', '64.96%', '0.21292']], 105: [['1', '5759', '8051', '72.15%', '0.17992'], ['2', '11482', '8051', '71.85%', '0.17960'], ['4', '22671', '8051', '72.13%', '0.17982']], 106: [['1', '5584', '7890', '76.83%', '0.15376'], ['2', '11115', '7890', '76.84%', '0.15361'], ['4', '21835', '7890', '76.83%', '0.15361']]}
def lab89(db,c,l):
 title=labs89[l][0];day=str(today83())
 out='<small>Basketball · Pregame</small><h1>'+title+' Lab</h1><div class="row">'+''.join(f'<a href="?hoops89={i}">{t}</a>' for i,(t,_) in labs89.items())+f'<a href="?l={l}">Archive and sync</a></div>'
 row=c.execute('select stamp,message from checks89 where league=?',(l,)).fetchone()
 latest=db.execute('select max(day) from games where league=?',(l,)).fetchone()[0]
 out+='<p>Archive through '+e(latest)+' · '+('Automatic checks paused' if off83.exists() else e(row[1])+' · '+e(row[0][:16])+' UTC' if row else 'Waiting for schedule check')+'</p>'
 out+='<p>Checks every five minutes while Atlas and automatic monitoring are running. The first forecast is locked before tipoff. Player estimates assume participation and use recent appearances. Injuries, confirmed lineups and neutral venues are not verified. Score and winner models are independent.</p>'
 games=list(c.execute('select start,h,o,raw,result,stamp from forecasts89 where league=? and day=? order by start',(l,day)))
 out+=f'<h2>{day} · {len(games)} saved</h2>'
 if not games:out+='<p>No eligible matchups saved today. Check the archive and schedule status above.</p>'
 for start,h,o,raw,result,stamp in games:
  p,m,t,people=json.loads(raw)
  out+=f'<article><small>{e(labclock(start))} · saved {e(labclock(stamp))}</small><h3>{e(o)} at {e(h)}</h3>'+table(['Team','Win estimate','Points'],[[e(o),f'{1-p:.1%}',f'{(t-m)/2:.1f}'],[e(h),f'{p:.1%}',f'{(t+m)/2:.1f}']])+f'<p>Home margin {m:+.1f} · Total {t:.1f}</p>'
  for team in [o,h]:
   subset=[v for v in people if v[0]==team]
   out+='<details><summary>'+e(team)+' · '+str(len(subset))+' players</summary>'
   for _,_,name,n,mins,probs in subset:
    out+=f'<details><summary>{e(name)} · {n} appearances · {mins:.1f} recent minutes</summary>'+table(['Threshold','Chance'],[[k+' '+str(limit)+'+',f'{v:.1%}'] for k,limit,v in zip(stats83,levels89,probs)])+'</details>'
   out+='</details>'
  out+='</article>'
 finals=[json.loads(r) for r, in c.execute('select result from forecasts89 where league=? and result is not null',(l,))]
 pending=c.execute('select count(*) from forecasts89 where league=? and result is null and day<?',(l,day)).fetchone()[0]
 out+=f'<h2>Forward results · {len(finals)} finals</h2><p>{pending} earlier games awaiting matching archive results</p>'
 if finals:
  out+=f'<p>Winners {mean(v[0] for v in finals):.1%} · Brier {mean(v[1] for v in finals):.4f} · Margin error {mean(v[2] for v in finals):.2f} · Total error {mean(v[3] for v in finals):.2f} · {sum(v[5] for v in finals)} excluded player forecasts</p>'
  rows=[]
  for k in stats83:
   v=[a for r in finals for a in r[4].get(k,[])]
   if v:rows.append([k,len(v),f'{mean(v):.5f}'])
  out+=table(['Target','Graded','Brier'],rows)
 models=models89[l];w=models['Winner'];years='2025 and 2026' if l==104 else '2025–26 and 2026–27 to date'
 out+=f'<h2>Historical model selection</h2><p>{years} · {w[2]:,} games. Winner accuracy was {w[7]:.1%} for Elo and {w[8]:.1%} for the fitted model. These seasons helped select the models and are separate from forward results.</p>'
 out+='<details><summary>Does more training history help?</summary><p>Same fitted winner model and same later games. The number of training seasons changes. Earlier results can still inform ratings. These comparisons do not switch the active model.</p>'+table(['Seasons','Training games','Evaluation games','Accuracy','Brier'],windows90[l])+'</details>'
 out+='<details><summary>All 17 comparisons</summary><p>Lower is better. Margin and total use average absolute error. Other rows use Brier probability error. Baselines use Elo for winners and a scaled rating gap for margins, recent scoring for totals, and player hit rates adjusted toward league rates. The fitted models use prior form, schedule and role data. Player samples count only players who appeared with usable box scores. Selection requires improvement on an earlier validation season and a gain above two date-grouped standard errors on the last two seasons. This is a screening rule.</p>'
 out+=table(['Category','Sample','Baseline','Fitted','Active'],[[k if k not in stats83 else k+' '+str(levels89[stats83.index(k)])+'+',f'{v[2]:,}',f'{v[3]:.5f}',f'{v[4]:.5f}','Fitted' if v[1] else 'Baseline'] for k,v in models.items()])+'</details>'
 return out

def wn88(db):
 import itertools
 games=list(db.execute("select day,season,id,home,away,h,a from games where league=104 and h>0 and a>0 and h!=a order by day,id"))
 out='<h1>WNBA · Historical trial</h1><p>Read-only replay using your WNBA archive. Each date is scored before its results enter the model. No NBA weights or live picks.</p>'
 if not games:return out+'<p>No WNBA finals. Open <a href="?l=104">Basketball</a> and sync.</p>'
 boxes=collections.defaultdict(dict)
 for gid,side,p,raw in db.execute('select game,side,player_id,stats from player_stats join games on game=games.id where league=104'):
  try:
   z=json.loads(raw)
   if float(z['Min'])>0:boxes[gid,side][p]=marks83([int(float(z[k])) for k in ('PTS','REB','AST','3PM','STL','BLK','TO')])
  except (ValueError,KeyError,TypeError):continue
 ratings=collections.defaultdict(float);summaries=collections.defaultdict(list);performance=collections.defaultdict(list)
 levels=[15,2,6,4,1,1,25,1,1,20,20,10,2,2]
 priorHits=[0]*14;priorCount=0
 season=None;skips=0;miss=0;played=0
 for day,group in itertools.groupby(games,key=lambda x:x[0]):
  batch=list(group)
  if batch[0][1]!=season:
   season=batch[0][1];history=collections.defaultdict(list)
   for t in ratings:ratings[t]*=.6
  changes=[]
  for _,s,i,h,o,x,y in batch:
   p=sigmoid((ratings[h]-ratings[o]+50)*math.log(10)/400)
   summaries[s].append([int((p>=.5)==(x>y)),int(x>y),(p-int(x>y))**2])
   changes.append((h,o,20*(int(x>y)-p)))
   for t,side,score in [(h,'H',x),(o,'A',y)]:
    actual=boxes[i,side]
    if len(actual)<5 or sum(z[0] for z in actual.values())!=score:
     skips+=1;continue
    hist=history[t][-20:];recent={n for r in hist[-5:] for n in r}
    played+=len(actual)
    for n in recent:
     rows=[r[n] for r in hist if n in r]
     if len(rows)<5:continue
     if n not in actual:miss+=1;continue
     for j,(v,limit) in enumerate(zip(zip(*rows),levels)):
      base=(priorHits[j]+1)/(priorCount+2)
      prob=(sum(u>=limit for u in v)+2*base)/(len(v)+2)
      hit=int(actual[n][j]>=limit)
      performance[j].append([prob,hit,(prob-hit)**2])
  for h,o,change in changes:ratings[h]+=change;ratings[o]-=change
  for _,_,i,h,o,x,y in batch:
   for t,side,score in [(h,'H',x),(o,'A',y)]:
    r=boxes[i,side]
    if len(r)>=5 and sum(v[0] for v in r.values())==score:
     priorCount+=len(r)
     for z in r.values():
      for j,limit in enumerate(levels):priorHits[j]+=int(z[j]>=limit)
    history[t].append(r if len(r)>=5 and sum(v[0] for v in r.values())==score else {})
 def teamrow(s,vals):
  a,b,c=map(mean,zip(*vals));return [e(s),len(vals),f'{a:.1%}',f'{b:.1%}',f'{c:.4f}']
 out+='<h2>Game winners</h2><p>Elo baseline with 50 home points and 60% season carryover. Lower Brier is better. Home only always chooses the listed home team.</p>'+table(['Season','Games','Elo','Home only','Brier'],[teamrow(k,v) for k,v in summaries.items()]+[teamrow('All',sum(summaries.values(),[]))])
 out+=f'<h2>Player thresholds</h2><p>{len(performance[0]):,} eligible appearances of {played:,} recorded. {miss:,} projected players absent or unmatched. {skips} team box scores excluded. Conditional on playing. Rates use five or more appearances in the prior 20 team games this season, a recent appearance in the last five and two appearances weighted at the prior league hit rate.</p>'
 rows=[]
 for j,v in sorted(performance.items()):
  if not v:continue
  a,b,c=map(mean,zip(*v));rows.append([stats83[j]+' '+str(levels[j])+'+',len(v),f'{a:.1%}',f'{b:.1%}',f'{c:.4f}'])
 return out+table(['Target','Sample','Mean probability','Observed','Brier'],rows)

def report88(c):
 groups=collections.defaultdict(list);pending=0
 for period,raw,body in c.execute('select period,l.body,f.body from court88 l left join finals83 f using(uid)'):
  if not body:pending+=1;continue
  p,lines=json.loads(raw);f=json.loads(body);winner=int(f['score'][0]>f['score'][1])
  errors=[]
  for team,name,k,t,v in lines:
   obs=f['teams'].get(team,{}).get(name)
   if obs:errors.append((v-int(obs[1][k]>=t))**2)
  groups[period].append([int((p>=.5)==winner),(p-winner)**2,len(errors),sum(errors)])
 out=f'<details><summary>Live NBA results · {sum(map(len,groups.values()))} graded periods · {pending} pending</summary><p>First fresh sample per game and period, captured automatically or on opening the live view. Player Brier excludes targets already reached, unconfirmed court status and unmatched players. Capture timing varies by feed availability.</p>'
 rows=[]
 last=c.execute('select stamp,message from checks89 where league=103').fetchone()
 if last:out+='<p>Last live check · '+e(last[0][:16])+' UTC · '+e(last[1])+'</p>'
 for period,values in sorted(groups.items()):
  a,b,n,total=map(sum,zip(*values))
  rows.append([period,len(values),f'{a/len(values):.1%}',f'{b/len(values):.4f}',n,f'{total/n:.4f}' if n else '—'])
 return out+table(['Period','Games','Winner','Win Brier','Open targets','Player Brier'],rows)+'</details>'
def live85(c,uid):
 row=c.execute('select p.start,p.home,p.away,t.body from picks p join trial85 t using(uid) where uid=?',(uid,)).fetchone()
 if not row:return '<p>No compatible pregame record.</p>'
 start,h,o,raw=row;r=json.loads(raw);gid=r['gid']
 if not re.fullmatch('[0-9]{10}',gid):return '<p>NBA game ID missing. Court status unknown.</p>'
 data=data85('https://cdn.nba.com/static/json/liveData/boxscore/boxscore_'+gid+'.json')
 g=data['game'];teams=[g['homeTeam'],g['awayTeam']]
 if g['gameId']!=gid or [t['teamTricode'] for t in teams]!=[abbr83.get(t.split()[-1]) for t in (h,o)]:raise ValueError()
 if g['gameStatus']!=2:return '<p>Game is outside live play. See NBA Lab for pregame or final results.</p>'
 stamp=parse83(data.get('_updated') or data['meta']['time'].replace(' ','T',1))
 if stamp.tzinfo is None or not -30<=(utc83()-stamp).total_seconds()<=90:raise ValueError()
 period=int(g['period']);clock=g['gameClock']
 def minutes(text):
  m=re.fullmatch(r'PT(?:(\d+)M)?(?:([\d.]+)S)?',text)
  return int(m[1] or 0)+float(m[2] or 0)/60
 left=minutes(clock);rem=max(0,4-period)*12+left
 if period<1 or not 0<=left<=(12 if period<=4 else 5) or rem<=0:raise ValueError()
 scores=[int(t['score']) for t in teams];diff=scores[0]-scores[1]
 fraction=rem/48
 p=.5+.5*math.erf((diff+(r['Margin'][0]*fraction if period<=4 else 0))/(math.sqrt(2)*max(1,13*math.sqrt(fraction))))
 out=f'<article><h2>{e(o)} {scores[1]} · {e(h)} {scores[0]}</h2><p>Period {period} · {int(left)}m {round(left%1*60)}s · {e(h)} win estimate {p:.1%}</p><p>Experimental · feed {e(str(stamp))}. Score and clock adjust the pregame margin. Player estimates use recorded stats and a Poisson approximation for remaining production. Future overtime and substitutions are unknown. Combined stats are approximate. No changes to locked forecasts.</p></article>'
 snap=props83(c,uid,start)
 liveLines=[]
 for team,b in zip((h,o),teams):
  players=b['players'];valid=sum(str(z.get('oncourt'))=='1' for z in players)==5 and all(str(z.get('oncourt')) in ('0','1') for z in players)
  roster={norm78(z[0]):z for t,(pl,_),_ in snap[1] if t==team for z in pl} if snap else {}
  out+='<h3>'+e(team)+'</h3>'
  for z in sorted(players,key=lambda v:str(v.get('oncourt'))!='1'):
   name=z['name'];status='Unknown' if not valid else 'On court' if str(z['oncourt'])=='1' else 'Off court'
   if z.get('status')=='INACTIVE':status='Inactive'
   elif z.get('notPlayingReason') in ('EJECTED','FOULED_OUT'):status='Inactive'
   stats=z['statistics'];m=minutes(stats['minutes']);prior=roster.get(norm78(name))
   v=marks83([int(stats[k]) for k in ('points','reboundsTotal','assists','threePointersMade','steals','blocks','turnovers')])
   out+=f'<details data-athlete="{e(team+name)}"><summary>{e(name)} · {status} · {m:.1f} min · {v[0]} PTS / {v[2]} REB / {v[3]} AST</summary>'
   if not prior or prior[3]<5 or status in ('Inactive','Unknown') or not m:out+='<p>No live forecast.</p></details>';continue
   mins=prior[2];expected=min(rem,max(0,mins-m)*.6+.4*rem*mins/48)
   if period>4:expected=rem*mins/48
   if status=='On court':expected=max(expected,min(rem,1.5))
   else:expected=min(expected,max(0,rem-1))
   rates=[expected*(val+obs)/max(1,mins+m) for (val,_),obs in zip(prior[4],v)]
   milestones=[1.]
   for k in (0,2,3,4,5):
    prob=remaining85(rates[k],10-v[k]);u=[0.]*(len(milestones)+1)
    for i,a in enumerate(milestones):u[i]+=a*(1-prob);u[i+1]+=a*prob
    milestones=u
   rows=[]
   for k,(_,labels) in enumerate(prior[4]):
    chances=[]
    for label in labels:
     t=int(label.split('+')[0])
     prob=sum(milestones[k-5:]) if k in (7,8) else remaining85(rates[k],t-v[k])
     if v[k]<t:liveLines.append([team,norm78(name),k,t,prob])
     chances.append(f'{t}+ {prob:.0%}' if v[k]<t else f'{t}+ reached')
    rows.append([stats83[k],v[k],' · '.join(chances)])
   out+=table(['Stat','Now','Estimated chances'],rows)+'</details>'
 if parse83(start)<=stamp and not c.execute('select 1 from finals83 where uid=?',(uid,)).fetchone():
  with c:c.execute('insert or ignore into court88 values(?,?,?,?)',(uid,period,stamp.isoformat(),json.dumps([p,liveLines])))
  out+='<p>First live view per period saved for Performance.</p>'
 return out

def store83():
 c=sqlite3.connect('nba-tests.sqlite',timeout=20)
 c.executescript("""
 create table if not exists power103(l integer,u text,base real,prob real,chosen integer,primary key(l,u));
 create table if not exists trial102(l integer,u text,chances text,active text,primary key(l,u));
 create table if not exists outcomes102(l integer,u text,observed text,outcome text,primary key(l,u));
 create table if not exists runs102(l integer,day text,n integer,tests text,primary key(l,day));
 create table if not exists pairs99(l,u,stamp,p,q,y,primary key(l,u));
 create table if not exists audit97(l integer,u text,d text,start text,h text,o text,stamp text,data text,note text,result text,primary key(l,u));
 create table if not exists final96(league integer,uid text,stamp text,note text,early text,raw text,primary key(league,uid));
 create table if not exists mlb92(uid text primary key,day text,body text);
 create table if not exists first92(uid text primary key,stamp text,raw text);
 create table if not exists forecasts89(league integer,uid text,day text,start text,stamp text,h text,o text,raw text,result text,primary key(league,uid));
 create table if not exists checks89(league integer primary key,stamp text,message text);
 create table if not exists court88(uid text,period integer,stamp text,body text,primary key(uid,period));
 create table if not exists trial85(uid text primary key,day text,stamp text,body text,result text);
 create table if not exists defense85(uid text primary key,day text,retry real,body text);
 create table if not exists picks(uid text primary key,day text,start text,home text,away text,prob real,created text,hs integer,vs integer);
 create table if not exists card83(uid text,stamp text,day text,start text,home text,away text,p real,raw real,info text,primary key(uid,stamp));
 create table if not exists finals83(uid text primary key,day text,source text,body text);
 create table if not exists jobs83(day text primary key,stamp text,message text);
 create table if not exists slate83(uid text primary key,day text,start text,home text,away text,state text);
 """)
 with c:
  for uid,(start,h,o,p) in nba_first.items():c.execute("insert or ignore into picks values(?,?,?,?,?,?,?,null,null)",(uid,'2026-12-29',start,h,o,p,nba_time))
 return c

abbr83=dict(zip('Hawks Celtics Nets Hornets Bulls Cavaliers Mavericks Nuggets Pistons Warriors Rockets Pacers Clippers Lakers Grizzlies Heat Bucks Timberwolves Pelicans Knicks Thunder Magic 76ers Suns Blazers Kings Spurs Raptors Jazz Wizards'.split(),'ATL BOS BKN CHA CHI CLE DAL DEN DET GSW HOU IND LAC LAL MEM MIA MIL MIN NOP NYK OKC ORL PHI PHX POR SAC SAS TOR UTA WAS'.split()))
def lineups83(day):
 url='https://stats.nba.com/js/data/leaders/00_daily_lineups_'+day.replace('-','')+'.json'
 with urllib.request.urlopen(url,timeout=8) as f:games=json.loads(f.read(2000000))['games']
 out={}
 for g in games:
  if str(g.get('gameStatus'))!='1':continue
  pair=[];teams=[]
  for t in ('homeTeam','awayTeam'):
   team=g[t];pair.append(team['teamAbbreviation']);players=team['players']
   active=[p for p in players if p.get('position') and p.get('rosterStatus')=='Active']
   confirmed=len(active)==5 and all(p['lineupStatus']=='Confirmed' for p in active)
   teams.append(dict(gid=str(g["gameId"]),confirmed=confirmed,starters=[p['playerName'] for p in active],inactive=[p['playerName'] for p in players if p.get('lineupStatus')=='Confirmed' and p.get('rosterStatus')=='Inactive'],roster=[p['playerName'] for p in players if p.get('lineupStatus')=='Confirmed']))
  out[tuple(pair)]=teams
 return out
def marks83(p):
 pts,reb,ast,three,stl,blk,to=p
 doubles=sum(x>=10 for x in [pts,reb,ast,stl,blk])
 return [pts,three,reb,ast,blk,stl,pts+reb+ast,int(doubles>=2),int(doubles>=3),pts+reb,pts+ast,reb+ast,stl+blk,to]
stats83=['PTS','3PM','REB','AST','BLK','STL','PRA','DD','TD','PR','PA','RA','STL+BLK','TO']
def extra83(rows,m):
 vals=[marks83([p[j] for j in (4,5,6,11,12,13,10)]) for p in rows]
 out=[]
 for j,limits in enumerate([(15,20,25,30,35,40),(15,20,25,30,35,40),(5,8,10,12,15),(1,2,3,4),(1,2,3,4,5)],9):
  arr=[v[j] for v in vals]
  out.append([round(mean(arr)*m/max(1,mean(p[2] for p in rows)),1),[f'{k}+ {mean(v>=k for v in arr):.1%}' for k in limits]])
 return out

def simulate83(uid,games,h,o,prob):
 # Bootstrap paired scoring deviations, preserving within-game scoring correlation.
 totals=[r[7] for t in (h,o) for r in games[t][-20:]]
 total=mean(totals)
 pool=[]
 for t,sign in ((h,1),(o,-1)):
  history=games[t][-30:];avg=mean(r[2] for r in history);pace=mean(r[7] for r in history)
  pool.extend(((r[2]-avg)*sign,r[7]-pace) for r in history)
 rng=random.Random(uid);diffs=[];sums=[]
 for _ in range(5000):
  diff,sc=rng.choice(pool)
  diffs.append(diff+rng.gauss(0,2));sums.append(total+sc+rng.gauss(0,3))
 diffs.sort()
 margin=-diffs[min(4999,max(0,int((1-prob)*5000)))]
 return dict(total=round(total,1),margin=round(margin,1),home=round((total+margin)/2,1),away=round((total-margin)/2,1),blow=mean(abs(v+margin)>=20 for v in diffs),close=mean(abs(v+margin)<=5 for v in diffs),low=round(sorted(sums)[500]),high=round(sorted(sums)[4499]))
def record83(c,uid,start,h,o,day,p,games,lines,data,stamp,ready,db=None):
 if not ready(uid,start,h,o):return
 when=utc83()
 if when.astimezone(east83).date().isoformat()!=day:return
 pair=lines.get((abbr83.get(h.split()[-1]),abbr83.get(o.split()[-1])),[{},{}])
 prev=c.execute('select info from card83 where uid=? order by stamp desc limit 1',(uid,)).fetchone()
 if prev:
  old=json.loads(prev[0])
  for j,z in enumerate(pair):
   if old['lines'][j].get('confirmed') and not z.get('confirmed'):pair[j]=old['lines'][j]
  if old['both'] and not (h in data and o in data):data={**old['reports'],**data}
 reports={t:dict(data.get(t,{})) for t in (h,o)}
 for t,z in zip([h,o],pair):
  if not z.get('confirmed'):continue
  names={norm78(p[1]):p[1] for r in games[t][-25:] for p in r[6]}
  for n in z['starters']+z['inactive']:
   for k in list(reports[t]):
    if norm78(k)==norm78(n):reports[t].pop(k)
   reports[t][names.get(norm78(n),n)]='Available' if n in z['starters'] else 'Out'
 both=all(t in data or z.get('confirmed') for t,z in zip((h,o),pair))
 raw=p
 if not isinstance(ready.model,str):
  model=ready.model[0]
  raw=calc78(p,model(h,o,[reports[h],reports[o]] if both else [{},{}]))
  raw=match99(db,c,103,day,h,o,raw)
 # Evaluate a calibration candidate separately, using only earlier settled dates.
 prior=list(c.execute("""select f.raw,p.hs>p.vs from card83 f join picks p on f.uid=p.uid where p.hs is not null and f.day<? and f.stamp=(select max(stamp) from card83 where uid=f.uid)""",(day,)))
 bucket=[(max(v,1-v),(v>=.5)==bool(y)) for v,y in prior if int(max(v,1-v)*10)==int(max(raw,1-raw)*10)]
 alt=raw
 if len(bucket)>=30:
  adj=sum(y-v for v,y in bucket)/(len(bucket)+100)
  alt=min(.99,max(.01,raw+adj*(1 if raw>=.5 else -1)))
 info=dict(propVersion=3,lines=pair,both=both,feed=stamp,reports=reports,sim=simulate83(uid,games,h,o,raw),count=len(bucket),model='team' if isinstance(ready.model,str) else 'rotation')
 last=c.execute('select stamp,info,raw from card83 where uid=? order by stamp desc limit 1',(uid,)).fetchone()
 if not retry96(c,103,uid,start) and last and json.loads(last[1]).get('propVersion')==3 and json.loads(last[1]).get('court') and json.loads(last[1])['lines']==pair and json.loads(last[1])['reports']==reports and last[2]==raw and (when-parse83(last[0])).total_seconds()<3600:return
 try:info['court']=court83(day,h,o,pair,games)
 except Exception:info['court']={}
 with c:
  if ready(uid,start,h,o) and utc83()<parse83(start):
   c.execute('insert or ignore into card83 values(?,?,?,?,?,?,?,?,?)',(uid,when.isoformat(),day,start,h,o,alt,raw,json.dumps(info)))
def result83(uid,b,h,o):
 match=b['header']['competitions'][0]
 if str(match['id'])!=uid or not match['status']['type']['completed']:raise ValueError('Awaiting final')
 sides={t['homeAway']:t for t in match['competitors']}
 final={'score':[],'teams':{},'periods':[]}
 for t,side in zip((h,o),('home','away')):
  part=sides[side]
  if t!=part['team']['displayName']:raise ValueError('Team mismatch')
  score=int(part['score']);final['score'].append(score)
  players={}
  for team,_,p,stats in monitor.boxlines(b):
   if team['id']!=part['team']['id']:continue
   if not stats.get('PTS','').isdigit():continue
   name=p['athlete']['displayName'];key=norm78(name)
   if key in players:raise ValueError('Ambiguous player')
   line=[int(stats[k].split('-')[0]) for k in ['PTS','REB','AST','3PT','STL','BLK','TO']]
   pm=stats.get('+/-','')
   if stats.get('MIN') in ('0','0:00','00:00','') and not any(line):continue
   players[key]=[name,marks83(line),stats.get('MIN',''),p.get('starter',False),int(pm) if re.fullmatch('[+-]?[0-9]+',pm) else None]
  if len(players)<5 or sum(p[1][0] for p in players.values())!=score:raise ValueError('Player totals do not reconcile')
  final['teams'][t]=players
 if min(final['score'])<=0 or final['score'][0]==final['score'][1]:raise ValueError('Invalid score')
 periods={}
 for play in b.get('plays',[]):
  if 'homeScore' in play and 'awayScore' in play:periods[int(play['period']['number'])]=[int(play['homeScore']),int(play['awayScore'])]
 if periods and periods[max(periods)]==final['score']:final['periods']=[periods[k] for k in sorted(periods)]
 return final
def props83(c,uid,start):
 snapshots=[]
 for table in ('props80','props79'):
  if not c.execute('select 1 from sqlite_master where name=?',(table,)).fetchone():continue
  for payload, in c.execute('select payload from '+table+' where uid=? order by stamp desc',(uid,)):
   snap=json.loads(payload)
   try:t=parse83(snap[0].replace('Model 2 · ','').replace('Model 3 · ','').split(' · ')[0])
   except ValueError:continue
   if t<parse83(start):snapshots.append((t,snap));break
 if uid in propfirst79:
  snap=propfirst79[uid];t=parse83(snap[0].split(' · ')[0])
  if t<parse83(start):snapshots.append((t,snap))
 return max(snapshots,key=lambda r:r[0])[1] if snapshots else None
def grade83(c):
 todo=list(c.execute('select uid,day,start,home,away from picks where uid not in (select uid from finals83) order by day desc'))
 errors=[]
 for uid,day,start,h,o in [x for x in todo if (utc83()-parse83(x[2])).total_seconds()>5400][:15]:
  if monitor.pause.is_set():break
  try:
   b=monitor.espn('nba',uid)
   if not b['header']['competitions'][0]['status']['type']['completed']:
    if (utc83()-parse83(start)).total_seconds()>21600:errors.append(h+' · unresolved final')
    continue
   result=result83(uid,b,h,o)
   scheduled=parse83(b['header']['competitions'][0]['date'])
   if abs((scheduled-parse83(start)).total_seconds())>3600:raise ValueError('Rescheduled game')
   with c:
    c.execute('insert or ignore into finals83 values(?,?,?,?)',(uid,day,'ESPN',json.dumps(result)))
    c.execute('update picks set hs=?,vs=? where uid=?',(*result['score'],uid))
  except Exception as ex:errors.append(h+' · '+str(ex)[:90])
 return errors
lines_cache83={}
def current83(day):
 if day!=str(today83()):return {}
 if lines_cache83.get('day')!=day or time.time()-lines_cache83.get('at',0)>55:
  try:value=lineups83(day)
  except Exception:value={}
  lines_cache83.update(day=day,at=time.time(),value=value)
 return lines_cache83['value']
def hybrid83(data,pair,games,h,o):
 res={k:dict(v) for k,v in data.items() if k in (h,o)}
 for t,z in zip((h,o),pair):
  if not z.get('confirmed'):continue
  current=res.setdefault(t,{})
  names={norm78(p[1]):p[1] for r in games[t][-25:] for p in r[6]}
  for n in z['starters']+z['inactive']:
   for k in list(current):
    if norm78(k)==norm78(n):current.pop(k)
   current[names.get(norm78(n),n)]='Available' if n in z['starters'] else 'Out'
 return res

def detail83(store,uid,h,o):
 row=store.execute('select stamp,info from card83 where uid=? order by stamp desc limit 1',(uid,)).fetchone()
 if not row:return ''
 at,info=row[0],json.loads(row[1]);v=info['sim']
 out='<details><summary>Lineups &amp; score range</summary><small>Pregame · '+labclock(at)+'</small>'
 for team,line in zip([h,o],info['lines']):
  label='Confirmed' if line.get('confirmed') else 'Expected' if line.get('starters') else 'Unavailable'
  out+='<p><b>'+e(team)+'</b> · '+label+'<br>'+e(', '.join(line.get('starters',[])))+'</p>'
  if line.get('inactive'):out+='<p>Confirmed inactive · '+e(', '.join(line['inactive']))+'</p>'
 out+=f"<p>Estimated score · {e(o)} {v['away']} at {e(h)} {v['home']}<br>Combined points · {v['total']} · middle 80% {v['low']}–{v['high']}<br>Within 5 points · {v['close']:.0%} · Margin of 20+ · {v['blow']:.0%}</p>"
 return out+'<p>5,000 experimental draws from recent scoring and margin variation, centered on the pregame win forecast. NBA starter labels are separate from projected minutes.</p></details>'+courtview83(info)

job83=threading.Lock();wake83=threading.Event()
off83=Path('nba-auto.off')
def sync83(day,warnings):
 if not Path('basket.enabled').exists() or monitor.pause.is_set():return
 if not monitor.lock.acquire(False):return
 try:
  with closing(sqlite3.connect('atlas.sqlite',timeout=15)) as db:
   yr=day.year+int(day.month>=9)
   latest=db.execute('select max(day) from games where league=103').fetchone()[0]
   if not latest or latest>=str(day-datetime.timedelta(days=1)):return
   if db.execute("select 1 from hoops where league=103 and year=? and julianday('now','localtime')-julianday(checked)<0.125",(yr,)).fetchone():return
   with db:
    issue=monitor.bseason(db,103,yr)
    db.execute('insert or replace into hoops values(?,?,?,?)',(103,yr,datetime.datetime.now().isoformat(timespec='minutes'),issue))
    if issue:warnings.append('Basketball sync · '+issue)
 except Exception as ex:warnings.append('Basketball sync · '+str(ex)[:100])
 finally:monitor.lock.release()
def cycle83():
 if not job83.acquire(False):return
 day=today83();warnings=[]
 try:
  with closing(store83()) as c:
   with closing(sqlite3.connect('file:atlas.sqlite?mode=ro',uri=True,timeout=10)) as archive:
    with c:
     for d,team,visitor,src in archive.execute("select day,home,away,source from games where league=103 and day>='2026-12-29' and day<?",(str(day),)):
      key=(src or ' ').split()[-1] if (src or '').strip() else ''
      if key.isdigit():c.execute("insert or ignore into slate83 values(?,?,?,?,?,'post')",(key,d,None,team,visitor))
   try:
    board,_,err=monitor.scoreboard('nba','',day.strftime('%Y%m%d'))
    if err:raise ValueError(err)
    with c:
     for ev in board['events']:
      h,o=nba_pair(ev)
      if parse83(ev['date']).astimezone(east83).date()!=day:continue
      c.execute('insert or replace into slate83 values(?,?,?,?,?,?)',(str(ev['id']),str(day),ev['date'],h,o,ev['status']['type']['state']))
    near=[r for r, in c.execute("select start from slate83 where day=? and state='pre'",(str(day),)) if 0<(parse83(r)-utc83()).total_seconds()<=43200]
    global fast84
    if any(0<(parse83(t)-utc83()).total_seconds()<=1800 for t in near):fast84=time.time()+190
    if near and not monitor.pause.is_set():
     if min((parse83(t)-utc83()).total_seconds() for t in near)>900:sync83(day,warnings)
     with closing(sqlite3.connect('file:atlas.sqlite?mode=ro',uri=True,timeout=15)) as db:
      prior=db.execute('select max(day) from games where league=103 and day<?',(str(day),)).fetchone()[0]
      if prior and prior<str(day-datetime.timedelta(days=1)):warnings.append('Archive through '+prior+' · check for missing finals')
      output=nba_lab(db,{'nbalab':str(day)})
      if 'New estimates paused' in output or 'New forecasts are paused' in output:warnings.append('Forecasts paused. Check NBA Lab and sync basketball.')
      if 'V2.1 paused' in output:warnings.append('Rotation forecast unavailable')
      if 'Injury feed unavailable' in output:warnings.append('Injury feed unavailable')
      if not current83(str(day)):warnings.append('Starter feed unavailable')
      if not c.execute('select 1 from card83 where day=?',(str(day),)).fetchone():warnings.append('No new rotation snapshots. Check archive dates.')
   except Exception as ex:warnings.append('Schedule or forecast · '+str(ex)[:140])
   warnings.extend(grade83(c))
   try:refresh85(c)
   except Exception as exc:warnings.append('Trial · '+str(exc)[:100])
   lost=sum(not start or parse83(start)<utc83() for start, in c.execute("select start from slate83 where day>=? and uid not in (select uid from picks)",(str(day-datetime.timedelta(days=1)),)))
   if lost:warnings.append(str(lost)+' recent games without a pregame forecast')
   with c:c.execute('insert or replace into jobs83 values(?,?,?)',(str(day),utc83().isoformat(),' · '.join(warnings[:5]) or 'Checked'))
 finally:job83.release()
fast84=0
def loop83():
 while True:
  try:
   if (wake83.is_set() or not off83.exists()) and not monitor.pause.is_set():
    wake83.clear();cycle83()
  except Exception as ex:
   with open('nba-performance.log','a') as f:f.write(str(utc83())+' '+str(ex)[:200]+'\n')
  wake83.wait(60 if time.time()<fast84 else 180 if 11<=utc83().astimezone(east83).hour<=23 else 900)
  if monitor.pause.is_set():time.sleep(10)

def percent83(x):return f'{x:.1%}'
def summary83(samples):
 if not samples:return [0,'—','—','—']
 return [len(samples),percent83(mean((v>=.5)==bool(y) for v,y in samples)),f'{mean((v-y)**2 for v,y in samples):.4f}',f'{-mean(math.log(max(1e-10,v if y else 1-v)) for v,y in samples):.3f}']
def performance83(c,q):
 day=today83()
 period=q.get('perf','7')
 since={'today':str(day),'7':str(day-datetime.timedelta(days=6)),'30':str(day-datetime.timedelta(days=29)),'season':str(day.year-int(day.month<9))+'-09-01','all':'1900-01-01'}.get(period,'1900-01-01')
 search=q.get('who','').strip()[:70].casefold()
 target=q.get('target','All')
 tables={r[0] for r in c.execute("select name from sqlite_master where type='table'")}
 head='<small class="now">NBA &nbsp; / &nbsp; Performance Center</small><h1>Forecast results</h1>'
 head+='<div class="row"><a href="?nbalab='+str(day)+'">NBA Lab ↗</a><form method=post action="/check"><input type=hidden name=token value="'+monitor.token+'"><button name=action value="perfRun">Check now</button><button name=action value="perfToggle">'+('Enable automatic checks' if off83.exists() else 'Pause automatic checks')+'</button></form></div>'
 last=c.execute('select stamp,message from jobs83 order by stamp desc limit 1').fetchone()
 head+='<p>'+('Checking now…' if job83.locked() or wake83.is_set() else 'Last check · '+e(last[0][:16])+' UTC · '+e(last[1]) if last else 'Waiting for the first check')+' · Automatic checks '+('paused' if off83.exists() else 'while Atlas runs')+'</p>'
 if job83.locked() or wake83.is_set():head+='<meta http-equiv="refresh" content="12">'
 options=[('today','Today'),('7','Last 7 days'),('30','Last 30 days'),('season','This season'),('all','All time')]
 head+='<form>'+sel('perf',options,period)+sel('target',[(k,k if k!='All' else 'All player stats') for k in ['All']+stats83],target)+'<input name=who placeholder="Team or player" value="'+e(search)+'"><button>Filter</button></form>'
 models=collections.defaultdict(list);days=collections.defaultdict(list);teams=collections.defaultdict(list)
 categories=collections.defaultdict(list);players=collections.defaultdict(list);limits=collections.defaultdict(list)
 lines=[];pending=0;coverage=collections.Counter();buckets=collections.defaultdict(list);sim=[];notes=[]
 matched=[];missed=[]
 for d,uid,h,o,start in c.execute("select day,uid,home,away,start from slate83 where day>=? and uid not in (select uid from picks)",(since,)):
  if not start or parse83(start)<utc83():missed.append(o+' at '+h+' · '+d)
 for uid,d,start,h,o,v,created,x,y in c.execute('select * from picks where day>=? order by day desc,start desc',(since,)):
  if parse83(created)>=parse83(start):continue
  final=c.execute('select body from finals83 where uid=?',(uid,)).fetchone()
  body=json.loads(final[0]) if final else None
  if body:x,y=body['score']
  teamok=not search or search in (h+' '+o).casefold()
  if x is None:
   if teamok:pending+=1
   continue
  choices=[('Results',v)]
  for tbl,label in [('shadow2','Team'),('nba_forecast21','Rotation')]:
   if tbl not in tables:continue
   row=c.execute('select prob,created from '+tbl+' where uid=? order by created desc limit 1',(uid,)).fetchone()
   if row and parse83(row[1])<parse83(start):choices.append((label,row[0]))
  p=choices[-1][1];winner=int(x>y);favorite=max(p,1-p)
  if teamok:
   for label,prob in choices:models[label].append((prob,winner))
   if len(choices)==3:matched.append(([z[1] for z in choices],winner))
   days[d].append((p,winner));teams[h].append((p,winner));teams[o].append((1-p,1-winner))
   favorite=max(p,1-p);buckets[min(9,int(10*favorite))].append((favorite,int((p>=.5)==bool(winner))))
   if not body:coverage['Awaiting box score']+=1
   trial=c.execute('select raw,p,info,stamp from card83 where uid=? order by stamp desc limit 1',(uid,)).fetchone()
   if trial and parse83(trial[3])<parse83(start):
    data=json.loads(trial[2]);sim.append([abs(data['sim']['total']-x-y),abs(data['sim']['margin']-x+y)])
    if data['count']>=30:
     models['Raw paired'].append((trial[0],winner));models['Calibration trial'].append((trial[1],winner))
  snap=props83(c,uid,start)
  detail=[];used=set()
  if body and snap:
   for team,(roster,_),listed in snap[1]:
    actual=body['teams'].get(team,{})
    for name,status,mins,n,stats in roster:
     if not teamok and search not in name.casefold():continue
     key=norm78(name)
     if key not in actual:coverage['No recorded minutes or unmatched']+=1;continue
     used.add((team,key))
     if n<5:coverage['Thin sample']+=1;continue
     coverage['Graded']+=1
     who,obs,realmins,started,pm=actual[key]
     errors=[]
     for k,(estimate,rates) in enumerate(stats):
      label=stats83[k]
      if target not in ('All',label):continue
      if k not in (7,8):categories[label].append(abs(estimate-obs[k]))
      probabilities=[]
      for rate in rates:
       limit,pc=rate.split();pr=float(pc[:-1])/100;hit=int(obs[k]>=int(limit[:-1]))
       limits[label+' '+limit].append((pr,hit));players[name].append((pr,hit));probabilities.append((pr-hit)**2)
      if k not in (7,8):errors.append(label+' '+str(estimate)+' → '+str(obs[k]))
      else:errors.append(label+' '+rates[0].split()[1]+' → '+str(obs[k]))
     if errors:detail.append([e(who),e(team),str(mins)+' → '+e(realmins),'<br>'.join(errors)])
   if teamok:coverage['No projection']+=sum((t,n) not in used for t,r in body['teams'].items() for n in r)
  elif teamok and body:coverage['No player snapshot']+=1
  if teamok or detail:
   text=f'{e(o)} {y} · {e(h)} {x}'
   grade='Correct' if (p>=.5)==bool(winner) else 'Miss'
   rows=table(['Player','Team','Minutes','Projected → actual'],detail) if detail else '<p>No matched player lines yet.</p>'
   if body and body.get('periods'):
    per=body['periods']
    rows='<p>Score after each period · '+e(' · '.join(str(b)+'–'+str(a) for a,b in per))+'</p>'+rows
   lines.append(f'<details><summary>{d} · {text} · {grade}</summary><p>{choices[-1][0]} forecast · {e(h if p>=.5 else o)} {favorite:.1%}</p>'+rows+'</details>')
 total=[r for group in days.values() for r in group]
 labels=['Group','Games','Correct','Brier ↓','Log loss ↓']
 out=head+'<section>'+''.join('<article><small>'+k+'</small><h2>'+str(val)+'</h2></article>' for k,val in [('Finals',len(total)),('Winner accuracy',summary83(total)[1]),('Pending',pending),('Player lines',coverage['Graded'])])+'</section>'
 out+=report88(c)+review87(c)+replay86()+audit85(c)
 if missed:out+='<details><summary>Missing pregame forecasts · '+str(len(missed))+'</summary>'+e(' · '.join(missed))+'</details>'
 out+='<p>Most recent eligible pregame estimate per game. Team views count each matchup for both teams. Player filters apply to player results. All dates Eastern.</p>'
 if total:
  out+='<h2>Winners</h2>'+table(labels,[[e(d)]+summary83(v) for d,v in days.items()])
  out+='<details><summary>Model comparison and calibration</summary>'+table(labels,[[e(k)]+summary83(v) for k,v in models.items()])
  if matched:out+='<h3>Same games only</h3>'+table(labels,[[k]+summary83([(a[j],y) for a,y in matched]) for j,k in enumerate(['Results','Team','Rotation'])])
  out+=table(['Confidence','Games','Expected','Observed'],[[f'{k*10}–{k*10+10}%',len(v),percent83(mean(p for p,y in v)),percent83(mean(y for p,y in v))] for k,v in sorted(buckets.items())])
  out+='<p>The calibration trial uses earlier settled dates only, after 30 forecasts in a confidence band. It never replaces the main model automatically.</p></details>'
  if sim:out+=f'<p>Mean absolute error across {len(sim)} simulations with finals · total {mean(z[0] for z in sim):.1f} points · margin {mean(z[1] for z in sim):.1f} points.</p>'
  out+='<details><summary>Team breakdown</summary>'+table(labels,[[e(k)]+summary83(v) for k,v in sorted(teams.items())])+'</details>'
 out+='<h2>Player forecasts</h2><p>'+e(' · '.join(f'{k} {v}' for k,v in coverage.items()) or 'No graded players in this view.')+'</p>'
 if limits:
  out+=table(['Stat','Appearances','Mean absolute error'],[[k,len(v),f'{mean(v):.2f}'] for k,v in categories.items()])
  out+='<details><summary>Threshold calibration</summary>'+table(['Target','Tests','Predicted','Observed','Brier ↓'],[[k,len(v),percent83(mean(p for p,y in v)),percent83(mean(y for p,y in v)),summary83(v)[2]] for k,v in limits.items()])+'</details>'
  out+='<details><summary>By player</summary>'+table(['Name','Thresholds','Predicted','Observed','Brier ↓'],[[e(k),len(v),percent83(mean(p for p,y in v)),percent83(mean(y for p,y in v)),summary83(v)[2]] for k,v in sorted(players.items())])+'</details>'
 out+='<p>Each threshold is one test. Multiple targets for one player are correlated. No recorded minutes, unmatched names and fewer than five prior appearances are excluded from player error.</p><h2>Game log</h2>'+''.join(lines[:60])
 if len(lines)>60:out+='<p>Showing the latest 60 games. Totals include the full selected period.</p>'
 return out

@functools.lru_cache(maxsize=1)
def stints83():
 path=Path('rotation83.txt')
 checksum='bc6e8fddb4fd15f67ab82c919d8b2254c5b28d0325ca79ae1cd039112673d5f4'
 raw=path.read_bytes() if path.exists() else b''
 if hashlib.sha256(raw).hexdigest()!=checksum:
  raw=update.download('releases/8.1.0/rotation83.txt')
  if hashlib.sha256(raw).hexdigest()!=checksum:raise ValueError('Unexpected rotation archive')
  path.write_bytes(raw)
 return json.loads(zlib.decompress(base64.b64decode(raw)))

def court83(day,h,o,pair,games):
 from collections import defaultdict,Counter
 res={}
 dataset=stints83()
 for t,line in zip((h,o),pair):
  profiles=defaultdict(list);units=Counter()
  teamgames=[row for row in dataset if row[0]<day and row[1]==t][-25:]
  if not teamgames:continue
  for d,_,margin,end,players,groups in teamgames:
   for name,seconds,pm,qpts in players:profiles[norm78(name)].append((seconds,pm,end-seconds,margin-pm,qpts))
   for idx,seconds in groups:units[tuple(sorted(players[j][0] for j in idx))]+=seconds
  byname={p[1] for r in games[t][-5:] for p in r[6]}
  inactive={norm78(n) for n in line.get('inactive',[])}
  stats=[];project=[]
  order={z[0]:z[1] for z in rotation(games[t],{n:'Out' for n in line.get('inactive',[])})[0]}
  for name in sorted(byname):
   rec=profiles.get(norm78(name))
   if not rec or len(rec)<5 or norm78(name) in inactive:continue
   on=sum(r[0] for r in rec);off=sum(r[2] for r in rec)
   q=[round(mean(r[4][j] for r in rec),1) for j in range(4)]
   value=round(2880*(sum(r[1] for r in rec)/on-sum(r[3] for r in rec)/off),1) if min(on,off)>=1800 else None
   if name in order and on:
    factor=min(1.5,order[name]*60*len(rec)/on)
    project.append([name,round(order[name],1),round(mean(r[4][0]+r[4][1] for r in rec)*factor,1),*[round(mean(r[4][j] for r in rec)*factor,1) for j in range(4)]])
   stats.append([name,len(rec),round(on/len(rec)/60,1),value,round(mean(r[4][0]+r[4][1] for r in rec),1),*q])
  five={norm78(n) for n in line.get('starters',[])}
  shared=sum(v for k,v in units.items() if {norm78(n) for n in k}==five)
  res[t]=dict(project=sorted(project,key=lambda x:-x[1]),through=teamgames[-1][0],n=len(teamgames),five=round(shared/60,1) if len(five)==5 else None,units=[[list(k),round(v/60,1)] for k,v in units.most_common(3)],stats=sorted(stats,key=lambda x:-x[2]))
 return res

def courtview83(info):
 text=''
 for team,row in info.get('court',{}).items():
  text+='<h3>'+e(team)+'</h3><p>'+str(row['n'])+' verified rotation logs through '+e(row['through'])+'. '
  if row['five'] is not None:text+='Listed starting five together · '+str(row['five'])+' minutes. '
  text+='</p>'+table(['Player','Games','MIN','On/off','1H','Q1','Q2','Q3','Q4'],[[e(r[0]),r[1],r[2],e(r[3]),*r[4:]] for r in row['stats']])
  if row.get('project'):text+='<details><summary>Experimental first-half and quarter points</summary><p>Prior scoring by period scaled to recent rotation minutes, capped at a 50% increase. Does not assume a confirmed minutes limit.</p>'+table(['Player','MIN','1H','Q1','Q2','Q3','Q4'],[[e(r[0]),*r[1:]] for r in row['project']])+'</details>'
  text+='<p>Most-used units</p>'+table(['Five players','Minutes'],[[e(' · '.join(names)),mins] for names,mins in row['units']])
 if not text:return '<p>Rotation data unavailable for this matchup.</p>'
 return '<details><summary>Rotation history and scoring by quarter</summary><p>First-half and quarter columns are historical points per appearance. On/off compares the team scoring margin per 48 minutes with the player on and off court, with 30 minutes required in each split. Descriptive only. Source · <a href="https://github.com/llimllib/nba_data">nba_data</a>, 2026–27 snapshot through December 29.</p>'+text+'</details>'

def nba_lab(db,q):
 day=q.get('nbalab','2026-12-29')
 try:
  if not re.fullmatch(r'20[0-9]{2}-[0-9]{2}-[0-9]{2}',day):raise ValueError()
  date=datetime.date.fromisoformat(day)
 except ValueError:return '<p>Invalid date</p>'
 out=tabs96(103,date)+labstyle+'<div id="lab" style="margin:0;padding:0"><small class="now">Basketball &nbsp; / &nbsp; NBA Lab</small><h1>'+date.strftime('%A, %b %d')+'</h1>'
 out+='<div class="spread"><form style="margin:0"><a aria-label="Previous day" href="?nbalab='+str(date-datetime.timedelta(days=1))+'">‹</a><input aria-label="Game date" type=date name=nbalab value="'+day+'" onchange="this.form.submit()"><a aria-label="Next day" href="?nbalab='+str(date+datetime.timedelta(days=1))+'">›</a><a href="?nbalab='+str(datetime.date.today())+'">Today</a></form><a href="?l=103">NBA archive ↗</a><a href="?perf=7">Performance ↗</a></div>'
 out+='<p>Each game shows the latest pregame win chances saved on this device. Final checks target five minutes before tipoff while automatic monitoring is on.</p>'
 first=day=='2026-12-29'
 rows=nba_games(db,day)
 history='<p>Original test · <a href="?nbalab=2026-12-29">December 29, 2026</a> · V1 frozen at 6:05 p.m. ET. <a href="https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-29_06_00PM.pdf">Injury report</a></p>'
 try:
  board,stamp,err=monitor.scoreboard('nba','',day.replace('-',''))
  events={str(ev['id']):ev for ev in board.get('events',[])}
 except Exception as exc:events={};err=str(exc)
 if err:out+='<p>Score feed warning · '+e(err)+'</p>'
 if first and rows and rows[-1][0]=='2026-12-27':
  try:
   prev,_,_=monitor.scoreboard('nba','','20261228')
   extra=[]
   for ev in prev['events']:
    c=ev['competitions'][0]
    if not c['status']['type']['completed']:continue
    h,a=nba_pair(ev)
    pts={t['homeAway']:int(t['score']) for t in c['competitors']}
    extra.append(('2026-12-28','2026-27',h,a,pts['home'],pts['away']))
   if len(extra)==4:
    rows.extend(extra)
    out+='<p>Four Dec 28 finals added temporarily for this test. Run Sync basketball to update the archive.</p>'
  except Exception:pass
 predict=None
 try:predict,scores,base,hist,n=nba_model(rows)
 except ValueError as exc:out+='<p>'+e(exc)+'</p>'
 if not rows or (first and len(rows)!=7087) or (rows and (date-datetime.date.fromisoformat(rows[-1][0])).days>2):
  out+='<p>Local history may be incomplete. Sync basketball. New forecasts are paused.</p>';predict=None
 history+='<p>Local model input · '+format(len(rows),',')+' games · through '+e(rows[-1][0] if rows else None)+'</p>'
 with closing(store83()) as store:
  store.execute('create table if not exists picks(uid text primary key,day text,start text,home text,away text,prob real,created text,hs integer,vs integer)')
  with store:
   for uid,(start,h,a,p) in nba_first.items():store.execute('insert or ignore into picks values(?,?,?,?,?,?,?,null,null)',(uid,'2026-12-29',start,h,a,p,nba_time))
   for uid,ev in events.items():
    try:
     if not uid.isdigit():continue
     h,a=nba_pair(ev);c=ev['competitions'][0];state=c['status']['type']
     now=datetime.datetime.now(datetime.timezone.utc)
     if day==str(today83()) and not first and predict and state['state']=='pre' and not err and min(len(hist[h]),len(hist[a]))>=5 and now<datetime.datetime.fromisoformat(ev['date'].replace('Z','+00:00')):
      store.execute('insert or ignore into picks values(?,?,?,?,?,?,?,null,null)',(uid,day,ev['date'],h,a,predict(day,h,a),now.isoformat()))
     if state['completed']:
      pts={t['homeAway']:int(t['score']) for t in c['competitors']}
      if pts['home']!=pts['away'] and min(pts.values())>0:
       store.execute('update picks set hs=?,vs=? where uid=? and home=? and away=? and day=?',(pts['home'],pts['away'],uid,h,a,day))
    except (KeyError,ValueError,IndexError,TypeError):continue
  saved=list(store.execute('select uid,start,home,away,prob,hs,vs from picks where day=? order by start,uid',(day,)))
  alerts=panel=''
  if predict:
   try:alerts,panel=v2panel(db,store,day,rows,saved,events,err,scores)
   except Exception as exc:alerts='<p>New estimates paused · '+e(exc)+'</p>'
  cards=deck82(store,saved,events)
 out+=labcontrols+'<div id="v2panel">'+alerts+cards+'</div><details class="audit"><summary>Backtests, model performance and archive coverage</summary>'+panel+history
 if predict:
  out+='<h2>V1 historical test</h2><p>Trained on '+str(n)+' games before July 2024. Each later game uses earlier dates only. Fixed logistic weights combine home advantage, Elo ratings, 6- and 25-game point margins and back-to-backs. Includes postseason games. Lower Brier scores are better.</p>'
  report=[]
  for label,sub in [('All held out',scores),('Current season',[z for z in scores if z[2]>='2026-10-01'])]:
   if not sub:continue
   avg=lambda f:sum(f(p,t) for p,t,_ in sub)/len(sub)
   report.append([label,len(sub),f'{avg(lambda p,t:(p>=.5)==t):.1%}',f'{avg(lambda p,t:t):.1%}',f'{avg(lambda p,t:(p-t)**2):.3f}',f'{avg(lambda p,t:(base-t)**2):.3f}'])
  out+=table(['Period','Games','Model','Home wins','Brier','Constant baseline'],report)
 out+='<h2>Stored NBA data</h2>'+table(['Season','Games','Latest','Player gaps'],[[e(s),n,e(d),g] for s,n,d,g in db.execute("select season,count(*),max(day),sum((select count(*) from player_stats where game=+g.id and side='H')<5 or (select count(*) from player_stats where game=+g.id and side='A')<5) from games g where league=103 group by season order by season desc")])
 return out+'</details></div>'

titles96={103:'NBA',104:'WNBA',105:'D1 Men',106:'D1 Women',100:'NFL',101:'FBS',102:'FCS',107:'NHL',108:'MLB'}
paths96={100:'football/nfl',101:'football/college-football',102:'football/college-football',104:'basketball/wnba',105:'basketball/mens-college-basketball',106:'basketball/womens-college-basketball',107:'hockey/nhl',108:'baseball/mlb'}
local96=threading.local()
def due96(start):
 return 0<(parse83(start)-utc83()).total_seconds()<=300
def locked96(c,l,u):
 return c.execute('select stamp,note from final96 where league=? and uid=?',(l,str(u))).fetchone()
def retry96(c,l,u,start):
 return getattr(local96,'final',False) and due96(start) and not locked96(c,l,u)
def avail96(l,h,o):
 cache=getattr(local96,'injuries',{})
 if l not in cache:
  cache[l]=[]
  try:
   with urllib.request.urlopen('https://site.api.espn.com/apis/site/v2/sports/'+paths96[l]+'/injuries',timeout=8) as f:d=json.loads(f.read(25000000))
   if -120<=(utc83()-parse83(d['timestamp'])).total_seconds()<3600:
    for team in d['injuries']:
     for r in team['injuries']:
      try:
       if not 0<=(utc83()-parse83(r['date'])).total_seconds()<7*86400:continue
       p=r['athlete'];code=(p.get('team') or {}).get('abbreviation')
       cache[l].append((team['displayName'],code,p['displayName'],r['status']))
      except (KeyError,ValueError,TypeError):continue
  except Exception:cache[l]=[]
  local96.injuries=cache
 return [(t,n,s) for team,code,n,s in cache[l] for t in (h,o) if t==team or (l in (100,107,108) and t==code)]
def close96(c,l,uid,start,day,h,o,body):
 if not retry96(c,l,uid,start):return
 reports=avail96(l,h,o);players=body['players'] if l==108 else body[1] if l<=102 else body[3]
 def active(row):
  team=(h,o)[row[0]] if l==108 else row[0] if l in labs89 else h if row[0]=='H' else o
  return not any(t==team and key94(row[2])==key94(n) and status.lower() in ('out','inactive','suspended','injured reserve','out for season') for t,n,status in reports)
 known=starters97(l,uid,h,o,start)
 before=len(players)
 try:unfiltered=shot97(l,body,h,o)[1]
 except Exception:unfiltered=[]
 def listed(p):
  s=int(p[0]==o) if l in labs89 else int(p[0]=='A')
  return (s,str(p[1])) in known
 players[:]=[p for p in players if (active(p) or listed(p)) and not (l==107 and p[3] and any(s==int(p[0]=='A') for s,i in known) and not listed(p))]
 note=(str(len(reports))+' recent injury entries · '+str(before-len(players))+' players excluded. '+' · '.join(n+' ('+s+')' for _,n,s in reports)) if reports else 'No recent matched injury entries · availability unconfirmed'
 if known:note+=' · Listed starters matched · '+', '.join(p[2] for p in players if listed(p))
 with c:
  c.execute('begin immediate')
  row=c.execute('select stamp,raw,start,h,o,day,result from forecasts89 where league=? and uid=?',(l,uid)).fetchone()
  if not row or row[6]!=None or tuple(row[3:6])!=(h,o,str(day)) or parse83(row[2])!=parse83(start) or not retry96(c,l,uid,start) or off83.exists() or monitor.pause.is_set():return
  stamp=utc83().isoformat()
  if parse83(stamp)>=parse83(start):return
  c.execute('insert into final96 values(?,?,?,?,?,?)',(l,uid,stamp,note,row[0],row[1]))
  try:
   kept={(s,p) for s,p,k,q in shot97(l,body,h,o)[1]}
   capture97(c,l,uid,start,day,h,o,body,row[:2],[v for v in unfiltered if tuple(v[:2]) not in kept],getattr(local96,'weather','') if l<=102 else '',known)
  except Exception as ex:log97(ex)
  c.execute('update forecasts89 set raw=?,stamp=? where league=? and uid=?',(json.dumps(body),stamp,l,uid))
def check96(l):
 local96.final=True;local96.injuries={}
 try:
  if l==103:
   injcache.pop('at',None);lines_cache83.pop('at',None);cycle83();return
  with closing(store83()) as c,closing(sqlite3.connect('file:atlas.sqlite?mode=ro',uri=True,timeout=10)) as db:
   d=today83()
   if l in labs89:cycle89(db,c,l,d)
   elif l==107:cycle90(db,c,d)
   elif l==108:cycle92(db,c,d)
   else:poll91(db,c,d,l!=100)
 except Exception as ex:
  with open('final-check.log','a') as f:f.write(str(utc83())+' '+str(l)+' '+str(ex)[:140]+'\n')
 finally:local96.final=False
def loop96():
 jobs={}
 while True:
  try:
   if not off83.exists() and not monitor.pause.is_set():
    with closing(store83()) as c:
     day=str(today83())
     rows=list(c.execute("select league,uid,start from forecasts89 where day=? and result is null union all select 103,uid,start from picks where day=? and hs is null union all select 103,uid,start from slate83 where day=? and state='pre'",(day,day,day)))
     for l,u,start in rows:
      if not start or not due96(start) or locked96(c,l,u):continue
      k=101 if l==102 else l
      if k in jobs and (jobs[k][0].is_alive() or time.time()-jobs[k][1]<35):continue
      th=threading.Thread(target=check96,args=(k,),daemon=True);jobs[k]=(th,time.time());th.start()
  except Exception as ex:
   with open('final-check.log','a') as f:f.write(str(ex)[:120]+'\n')
  time.sleep(5)
def badge96(c,l,u,start):
 row=locked96(c,l,u)
 if row:return '<div class="stamp96">Final forecast · '+e(labclock(row[0]))+'</div><details><summary>Availability check</summary><p>'+e(row[1])+'</p></details>'
 when=parse83(start)-datetime.timedelta(minutes=5)
 return '<div class="stamp96">'+('Earlier forecast · final check missed' if utc83()>=parse83(start) else 'Earlier forecast · checks paused' if off83.exists() else 'Final check pending' if due96(start) else 'Early forecast · final check '+e(labclock(when.isoformat())))+'</div>'

style96="""<style>
.tabs96{display:flex;gap:6px;flex-wrap:wrap;margin:12px 0 22px}.tabs96 a{padding:8px 13px;border:1px solid var(--edge);border-radius:24px;color:#ccd7ed;text-decoration:none}.tabs96 a[aria-current]{background:#76ebc7;color:#082f29;font-weight:700}
#lab .stamp96{font-size:13px;color:#8de7ca;padding:9px 0}
#lab .player summary{display:flex!important;justify-content:space-between;align-items:center;gap:10px;padding:12px 0}
#lab .player summary b{font-size:14px;overflow-wrap:anywhere}
#lab .player summary span{max-width:48%;font-size:13px;color:#86eaca;font-weight:600}
#lab .player summary small{display:block;color:#aebcd1;margin-top:5px}
#lab .player .metric96{padding:8px 0;border-top:1px solid #2d4055}
#lab .metric96 strong{font-size:13px}#lab .rates{margin-bottom:5px}
#lab .rates span{font-size:13px;white-space:nowrap}
#lab .roster select{width:100%;margin:8px 0}
#lab .deck>*{min-width:0}#lab .game{overflow-wrap:anywhere}
#lab .game summary{cursor:pointer}
</style>
<script>
function choose96(s){
 const root=s.closest('.roster');
 root.querySelectorAll('.player').forEach(p=>{
 const ms=Array.from(p.querySelectorAll('.metric96')),a=ms.find(m=>m.dataset.stat===s.value);
 ms.forEach(m=>m.hidden=!!s.value&&m!==a);
 const v=p.querySelector('.quick96');
 v.textContent=s.value?(a?a.dataset.short:'—'):v.dataset.base;
 });
}
document.addEventListener('change',ev=>{if(ev.target.matches('.market96'))choose96(ev.target)})
</script>"""
def tabs96(l,day):
 return style96+'<small>Game day</small><h1>Prediction Lab</h1><nav class="tabs96">'+''.join('<a '+('aria-current="page" ' if k==l else '')+'href="?'+('nbalab='+str(day) if k==103 else 'lab96='+str(k)+'&amp;date='+str(day))+'">'+n+'</a>' for k,n in titles96.items())+'<a href="?learning=1">Learning Center</a><a href="?props101='+str(l)+'">Prop results</a><a href="?audit97='+str(l)+'">Engine report ↗</a></nav>'
def props96(rows):
 if not rows:return '<p>Player history unavailable for this matchup.</p>'
 markets=list(dict.fromkeys(m for _,_,_,stats in rows for m in stats))
 out='<details class="roster"><summary>Player props · '+str(len(rows))+'</summary><select class="market96" aria-label="Filter player stat"><option value="">All stats</option>'+''.join('<option>'+e(m)+'</option>' for m in markets)+'</select><small>Select a player to see the chance of reaching each mark if they play.</small><input type="search" class="find100" placeholder="Find a player" aria-label="Find a player in this game"><output></output>'
 for team,name,sub,stats in rows:
  if not stats:continue
  first=next(iter(stats));value,rates=stats[first]
  quick=(str(value)+' '+first if value!=None else first+' '+rates[0][0]+' · '+rates[0][1] if rates else 'Small sample')
  out+='<details class="player" data-name="'+e(name)+'"><summary><b>'+e(name)+'<small>'+e(team)+' · '+e(sub)+'</small></b><span class="quick96" data-base="'+e(quick)+'">'+e(quick)+'</span></summary>'
  for title,(v,rates) in stats.items():
   short=str(v)+' projected' if v!=None else ' · '.join(rates[0]) if rates else 'Small sample'
   out+='<div class="metric96" data-stat="'+e(title)+'" data-short="'+e(short)+'"><strong>'+e(title)+(' · '+e(v)+' projected' if v!=None else '')+'</strong><div class="rates">'+(''.join('<span style="--chance:'+str(float(p[:-1]) if str(p).endswith('%') and str(p)[:-1].replace('.','',1).isdigit() else 0)+'%">'+e(k)+'<b>'+e(p)+'</b></span>' for k,p in rates) or 'Fewer than five appearances')+'</div></div>'
  out+='</details>'
 return out+'</details>'
def player82(snap):
 stamp,teams=snap;rows=[]
 labels=['Points','Threes','Rebounds','Assists','Blocks','Steals','PRA','Double-double','Triple-double','Points + rebounds','Points + assists','Rebounds + assists','Steals + blocks','Turnovers']
 for team,(players,m),listed in teams:
  for name,status,mins,count,markets in players:
   stats={}
   for j,(label,(v,rates)) in enumerate(zip(labels,markets)):
    stats[label]=(None if j in (7,8) else v,[(r.split()[0] if j not in (7,8) else 'Chance',r.split()[-1]) for r in rates] if count>=5 else [])
   rows.append((team,name,f'{mins} min · {count} games'+(' · '+status if status else '')+(' · Unconfirmed' if not listed else '')+(' · Partial rotation' if m<239 else ''),stats))
 return props96(rows)+'<details><summary>Player inputs</summary><p>'+e(stamp)+'</p>Pregame estimates use recent minutes and player history. PRA combines points, rebounds and assists. Rounded percentages are estimates.</details>'
def decode96(l,r,h,o):
 if l==108:(p,m,t),players=r['team'],r['players']
 elif l in leagues91:(p,m,t),players=r[:2]
 else:p,m,t,players=r
 rows=[]
 for v in players:
  team,pid,name=v[:3];stats={}
  if l in labs89:
   n=v[3];sub=f'{n} games · {v[4]} min'
   pairs=zip(stats83,levels89,v[-1])
  else:
   team=(h,o)[team] if l==108 else h if team=='H' else o
   sub=str(v[4] if l in (107,108) else v[3])+' games'
   if l in (107,108) and v[3]:sub+=' · If starting'
   targets=limits92 if l==108 else targets90 if l==107 else limits91
   pairs=((targets[j][0],targets[j][1],prob) for j,prob in v[-1])
  for label,k,prob in pairs:stats.setdefault(label,(None,[]))[1].append((str(k)+'+',f'{prob:.1%}'))
  rows.append((team,name,sub,stats))
 return p,m,t,rows
def hub96(db,c,l,q):
 try:d=datetime.date.fromisoformat(q.get('date',str(today83())))
 except ValueError:d=today83()
 if not 2000<=d.year<=2100:d=today83()
 out=tabs96(l,d)+labstyle+'<div id="lab"><small>'+titles96[l]+' · Pregame</small><h2>'+d.strftime('%A, %b %d')+'</h2>'
 out+=f'<div class="spread"><form><input type="hidden" name="lab96" value="{l}"><a href="?lab96={l}&amp;date={d-datetime.timedelta(days=1)}">‹</a> <input aria-label="Game date" type="date" name="date" value="{d}" onchange="this.form.submit()"> <a href="?lab96={l}&amp;date={d+datetime.timedelta(days=1)}">›</a></form><a href="?l={l}">Archive &amp; sync</a></div>'
 check=c.execute('select stamp,message from checks89 where league=?',(l,)).fetchone()
 latest=db.execute('select max(day) from games where league=?',(l,)).fetchone()[0]
 out+='<p>Archive through '+e(latest)+' · '+('Checks paused' if off83.exists() else e(check[1])+' · '+labclock(check[0]) if check else 'Waiting for schedule')+'</p>'
 key={100:'nfl',101:'fbs',102:'fcs',104:'wnba',105:'men',106:'women',107:'nhl',108:'mlb'}[l]
 out+=f'<a href="?live={key}">Live scores ↗</a><p>With monitoring on, final checks run about 5 minutes before game time.</p>'
 out+=labcontrols.replace('>Live<','>Started / awaiting result<').replace('>Final<','>Graded<')+'<div id="v2panel"><div class="deck">'
 count=0
 for uid,start,h,o,raw,stamp,res in c.execute('select uid,start,h,o,raw,stamp,result from forecasts89 where league=? and day=? order by start',(l,str(d))):
  r=json.loads(raw);p,m,t,rows=decode96(l,r,h,o);count+=1
  state='post' if res else 'pre' if parse83(start)>utc83() else 'in'
  status={'post':'Graded','pre':'Upcoming','in':'Awaiting result'}[state]
  if res:
   correct=json.loads(res)[0]
   status='Tie' if correct is None else 'Correct' if correct else 'Miss'
  out+='<article class="game" id="match'+e(uid)+'" data-state="'+state+'" data-team="'+e(o+' '+h)+'" data-players="'+e(' '.join(x[1] for x in rows))+'"><div class="spread"><small>'+labclock(start)+'</small><span class="chip">'+status+'</span></div>'
  for team,ch,role,score in [(o,1-p,'Away',(t-m)/2),(h,p,'Home',(t+m)/2)]:
   out+='<div class="duel'+(' pick' if ch>.5 else '')+'"><b class="code">'+e(team[:3].upper())+'</b><div class="club">'+e(team)+'<small>'+('Neutral' if l in leagues91 and r[2] else role)+'</small></div><b>'+f'{score:.1f}</b><span class="pct">{ch:.1%}</span></div>'
  out+=f'<div class="rail"><div style="width:{max(p,1-p):.2%}"></div></div><div class="note">Projected total {t:.1f} · Saved {labclock(stamp)}</div>'+badge96(c,l,uid,start)+props96(rows)
  why='Team ratings, results and player history. Injury checks filter reported absences from props. They do not reweight team odds.'
  if l==108:why+=' Probable starters · '+' / '.join(r['starters'])+' · '+str(sum(r['lineups']))+' listed lineups · '+r['park']+' · Weather (context only) '+r['weather']
  if l==107:why+=' Includes overtime and shootouts. Goalie props assume a start.'
  if l in leagues91:why+=' Player estimates assume offensive involvement.'+(' FBS vs FCS.' if r[3] else '')
  out+='<details><summary>Forecast inputs</summary><p>'+e(why)+'</p></details></article>'
 out+='</div><p id="noGames" hidden>No matching games</p>'+('' if count else '<p>No eligible forecasts saved for this date.</p>')+'</div>'
 audit=lab92(db,c) if l==108 else panel90(db,c) if l==107 else lab91(db,c,l) if l in leagues91 else lab89(db,c,l)
 return out+'<details class="audit"><summary>Results &amp; backtests</summary>'+audit[audit.index('<h2>Forward results'):]+'</details></div>'

cal97={100: {}, 101: {}, 102: {'5': 1.1, '6': 1.1, '7': 1.2}, 103: {}, 104: {}, 105: {}, 106: {}, 107: {}, 108: {}}
tests97={100: {'3': [842, 0.7268409, 0.1788714, 0.1788714, 0.3860157, 0.3622328], '4': [842, 0.8230404, 0.1272476, 0.1272476, 0.1970624, 0.1864608], '5': [2348, 0.7240204, 0.1864576, 0.1864996, 0.3514485, 0.3475298], '6': [2348, 0.8143101, 0.1355397, 0.1352462, 0.1988448, 0.2044293], '7': [2348, 0.7112436, 0.1875225, 0.1875225, 0.3629556, 0.3586031], '0': [387, 0.6382429, 0.2234199, 0.2226953, 0.6527301, 0.6459948], '1': [387, 0.6408269, 0.2228787, 0.223085, 0.3894883, 0.4005168], '2': [387, 0.6098191, 0.2287091, 0.2300317, 0.4492931, 0.4237726], 'win': [268, 0.6156716, 0.2226097, 0.2226097, 0.562037, 0.5298507]}, 101: {'5': [5351, 0.6890301, 0.2007806, 0.20089, 0.3990122, 0.384601], '6': [5351, 0.7806018, 0.1541851, 0.1544014, 0.242605, 0.2334143], '7': [5351, 0.718931, 0.1877961, 0.1876933, 0.3701901, 0.357877], '3': [3661, 0.6981699, 0.1977257, 0.1977242, 0.3903433, 0.3684786], '4': [3661, 0.7937722, 0.1457112, 0.1460684, 0.2231398, 0.2130565], '0': [1212, 0.6625413, 0.2181523, 0.2181523, 0.5059722, 0.5272277], '1': [1212, 0.7062706, 0.1948716, 0.1948716, 0.2966401, 0.3135314], '2': [1212, 0.910066, 0.0750223, 0.0750247, 0.1092481, 0.0973597], 'win': [945, 0.7449735, 0.1692843, 0.1691336, 0.6357277, 0.6455026]}, 102: {'5': [3799, 0.7112398, 0.1940619, 0.193393, 0.3920456, 0.360358], '6': [3799, 0.7920505, 0.1477655, 0.1472152, 0.250521, 0.2161095], '7': [3799, 0.7365096, 0.1851291, 0.1838657, 0.3721185, 0.3340353], '0': [856, 0.661215, 0.2136636, 0.2136636, 0.4630004, 0.4626168], '1': [856, 0.7441589, 0.1756659, 0.1756659, 0.261018, 0.260514], '2': [856, 0.8726636, 0.1004198, 0.1031628, 0.1070177, 0.1273364], '3': [2458, 0.7099268, 0.19411, 0.1940264, 0.398153, 0.3832384], '4': [2458, 0.7937347, 0.1485877, 0.1490542, 0.2303495, 0.226607], 'win': [674, 0.6973294, 0.1927408, 0.1947653, 0.5666032, 0.5667656]}, 103: {'win': [1307, 0.7008416, 0.2009307, 0.2026151, 0.5616477, 0.5386381], '0/10': [24518, 0.77645, 0.1543041, 0.1543041, 0.4962436, 0.4903744], '0/15': [24518, 0.812342, 0.1295564, 0.1295564, 0.2996673, 0.2948038], '0/20': [24518, 0.8770699, 0.087642, 0.087642, 0.165429, 0.1589852], '0/25': [24518, 0.930704, 0.051446, 0.051446, 0.083079, 0.0772902], '0/30': [24518, 0.966596, 0.0262229, 0.0262229, 0.0390332, 0.0340566], '0/35': [24518, 0.9873154, 0.0112458, 0.0112458, 0.0143879, 0.0128069], '0/40': [24518, 0.9950241, 0.0045653, 0.0045653, 0.0054449, 0.0049759], '1/1': [24518, 0.7512848, 0.1686527, 0.1686527, 0.5863366, 0.5813688], '1/2': [24518, 0.7383963, 0.1696982, 0.1696982, 0.3462138, 0.3421976], '1/3': [24518, 0.8252712, 0.1216571, 0.1216571, 0.1861818, 0.1820703], '1/4': [24518, 0.9085162, 0.0722873, 0.0722873, 0.09486, 0.0909944], '1/5': [24518, 0.9594176, 0.0360919, 0.0360919, 0.0450372, 0.0403785], '2/4': [24518, 0.7330125, 0.174466, 0.174466, 0.4995563, 0.4934742], '2/6': [24518, 0.8021861, 0.138703, 0.138703, 0.2827874, 0.2776328], '2/8': [24518, 0.8807407, 0.0873907, 0.0873907, 0.1491568, 0.1457297], '2/10': [24518, 0.9346602, 0.0501394, 0.0501394, 0.0763622, 0.0743127], '2/12': [24518, 0.9656987, 0.0264142, 0.0264142, 0.0362253, 0.0355249], '3/2': [24518, 0.7465943, 0.1677511, 0.1677511, 0.5643628, 0.5620361], '3/4': [24518, 0.8249042, 0.1234262, 0.1234262, 0.2822975, 0.2693531], '3/6': [24518, 0.8986867, 0.0718535, 0.0718535, 0.1350266, 0.1230117], '3/8': [24518, 0.949221, 0.0379614, 0.0379614, 0.0602277, 0.0527776], '3/10': [24518, 0.9780162, 0.0180684, 0.0180684, 0.0256733, 0.022147], '4/1': [24518, 0.7200832, 0.1870103, 0.1870103, 0.3199987, 0.3178889], '4/2': [24518, 0.9052125, 0.0767695, 0.0767695, 0.098316, 0.0978057], '4/3': [24518, 0.9703483, 0.0261529, 0.0261529, 0.0297216, 0.0301411], '5/1': [24518, 0.6326372, 0.2243879, 0.2243879, 0.4989709, 0.4964516], '5/2': [24518, 0.8058569, 0.1454104, 0.1454104, 0.1968909, 0.1957337], '5/3': [24518, 0.9353536, 0.0579228, 0.0579228, 0.064184, 0.0647687], '6/15': [24518, 0.7895424, 0.1443612, 0.1443612, 0.5527555, 0.5444163], '6/20': [24518, 0.8003508, 0.1367544, 0.1367544, 0.3998289, 0.3914675], '6/25': [24518, 0.8388531, 0.1128373, 0.1128373, 0.2696765, 0.2577698], '6/30': [24518, 0.8858798, 0.0819925, 0.0819925, 0.1715449, 0.1569051], '6/35': [24518, 0.9252386, 0.0551012, 0.0551012, 0.1015368, 0.0901786], '6/40': [24518, 0.9548087, 0.0333528, 0.0333528, 0.0548969, 0.0491068], '6/45': [24518, 0.9780977, 0.01781, 0.01781, 0.0278945, 0.0235337], '6/50': [24518, 0.9895179, 0.0088035, 0.0088035, 0.0125183, 0.010686], '7/1': [24518, 0.9315605, 0.0541981, 0.0541981, 0.0760286, 0.0747206], '8/1': [24518, 0.9954319, 0.0040663, 0.0040663, 0.0041361, 0.0045273], '9/15': [24518, 0.7770618, 0.1504828, 0.1504828, 0.4722086, 0.4650461], '9/20': [24518, 0.8111184, 0.130769, 0.130769, 0.3118743, 0.3044294], '9/25': [24518, 0.8668325, 0.0945605, 0.0945605, 0.1904653, 0.1750958], '9/30': [24518, 0.917326, 0.0605214, 0.0605214, 0.1060195, 0.095644], '9/35': [24518, 0.9555837, 0.0341871, 0.0341871, 0.0533743, 0.047353], '9/40': [24518, 0.9793213, 0.0170879, 0.0170879, 0.0250387, 0.0215352], '10/15': [24518, 0.7990048, 0.13683, 0.13683, 0.4018971, 0.3961579], '10/20': [24518, 0.8500286, 0.1081446, 0.1081446, 0.2515682, 0.2479403], '10/25': [24518, 0.893466, 0.0753769, 0.0753769, 0.1511685, 0.1434048], '10/30': [24518, 0.9371482, 0.0468901, 0.0468901, 0.0840972, 0.074639], '10/35': [24518, 0.9637001, 0.0264405, 0.0264405, 0.0414916, 0.0371564], '10/40': [24518, 0.9849498, 0.012825, 0.012825, 0.0187797, 0.0152541], '11/5': [24518, 0.7752264, 0.1531224, 0.1531224, 0.6337623, 0.6259891], '11/8': [24518, 0.7775512, 0.1522164, 0.1522164, 0.3831614, 0.3742964], '11/10': [24518, 0.8225385, 0.1236464, 0.1236464, 0.2520237, 0.2414145], '11/12': [24518, 0.8768252, 0.0898323, 0.0898323, 0.158763, 0.1494412], '11/15': [24518, 0.9400033, 0.0456523, 0.0456523, 0.0707317, 0.064728], '12/1': [24518, 0.6916143, 0.2018199, 0.2018199, 0.6346107, 0.6355331], '12/2': [24518, 0.6896974, 0.1966849, 0.1966849, 0.3373175, 0.3401175], '12/3': [24518, 0.843258, 0.1207209, 0.1207209, 0.1570407, 0.159597], '12/4': [24518, 0.9327433, 0.058804, 0.058804, 0.0665933, 0.0678685], '13/1': [24518, 0.7168203, 0.1866271, 0.1866271, 0.6408469, 0.6431601], '13/2': [24518, 0.736724, 0.1778907, 0.1778907, 0.3483966, 0.3549229], '13/3': [24518, 0.8399543, 0.1134085, 0.1134085, 0.1717332, 0.1720777], '13/4': [24518, 0.9205074, 0.0621105, 0.0621105, 0.0785711, 0.0798189], '13/5': [24518, 0.9661881, 0.0291434, 0.0291434, 0.0325946, 0.0339343]}, 104: {'win': [354, 0.6581921, 0.210835, 0.2093505, 0.5639404, 0.5536723], '0': [5730, 0.8397906, 0.1122171, 0.1122171, 0.2305765, 0.2268761], '1': [5730, 0.7877836, 0.1455444, 0.1454004, 0.2360732, 0.2418848], '2': [5730, 0.860733, 0.1079218, 0.1079218, 0.2222066, 0.2202443], '3': [5730, 0.8584642, 0.1052484, 0.1056459, 0.2201609, 0.2141361], '4': [5730, 0.7602094, 0.1692671, 0.1692671, 0.2679737, 0.2844677], '5': [5730, 0.6411867, 0.2203293, 0.2204083, 0.4636516, 0.482548], '6': [5730, 0.8635253, 0.0945117, 0.0945117, 0.2039921, 0.1954625], '7': [5730, 0.9385689, 0.0445833, 0.0445833, 0.0612552, 0.0642234], '8': [5730, 0.9979058, 0.0019236, 0.0019236, 0.0017355, 0.0020942], '9': [5730, 0.8497382, 0.1077253, 0.1077253, 0.2378391, 0.2326353], '10': [5730, 0.8593368, 0.0954485, 0.0954485, 0.1911055, 0.1860384], '11': [5730, 0.8675393, 0.0961211, 0.0965528, 0.1949768, 0.1835951], '12': [5730, 0.7167539, 0.1838519, 0.1838519, 0.2948757, 0.3216405], '13': [5730, 0.7115183, 0.186197, 0.186197, 0.3435144, 0.3661431]}, 105: {'0': [90180, 0.8465957, 0.1075733, 0.1075733, 0.1785923, 0.1764582], '1': [90180, 0.8060324, 0.1297652, 0.1297652, 0.2203776, 0.2188955], '2': [90180, 0.8321801, 0.1190762, 0.1190762, 0.1992244, 0.1956975], '3': [90180, 0.8931249, 0.0785861, 0.0785861, 0.1248179, 0.123564], '4': [90180, 0.7837214, 0.1543498, 0.1543498, 0.2456259, 0.2456642], '5': [90180, 0.6493679, 0.2163669, 0.2163669, 0.4464726, 0.445265], '6': [90180, 0.8866378, 0.0818577, 0.0818577, 0.1283309, 0.1237747], '7': [90180, 0.9683078, 0.0274196, 0.0274196, 0.0341879, 0.0316478], '8': [90180, 0.9997893, 0.0002123, 0.0002123, 0.0003183, 0.0002107], '9': [90180, 0.8446884, 0.1075266, 0.1075266, 0.1822502, 0.1774451], '10': [90180, 0.8919716, 0.0782005, 0.0782005, 0.1211793, 0.117831], '11': [90180, 0.8920049, 0.0811253, 0.0811253, 0.116957, 0.1134731], '12': [90180, 0.7375471, 0.1758609, 0.1758609, 0.2804711, 0.2799179], '13': [90180, 0.7333777, 0.1756698, 0.1756698, 0.3175631, 0.3079951], 'win': [5843, 0.7069998, 0.1879822, 0.1879822, 0.656866, 0.6404244]}, 106: {'0': [90836, 0.8808182, 0.0861376, 0.0861376, 0.1313225, 0.1312255], '1': [90836, 0.8479017, 0.1065583, 0.1065583, 0.1640347, 0.1635475], '2': [90836, 0.8353736, 0.1164916, 0.1164916, 0.2004306, 0.2000969], '3': [90836, 0.9021974, 0.0735898, 0.0735898, 0.1090733, 0.1087895], '4': [90836, 0.7958849, 0.1470335, 0.1470335, 0.2274924, 0.2267383], '5': [90836, 0.6712537, 0.2087686, 0.2087686, 0.4837357, 0.4896187], '6': [90836, 0.9121934, 0.0658385, 0.0658385, 0.0960346, 0.0967238], '7': [90836, 0.9670615, 0.0278991, 0.0278991, 0.0339978, 0.0334559], '8': [90836, 0.9998018, 0.0001973, 0.0001973, 0.0003122, 0.0001982], '9': [90836, 0.8756991, 0.089528, 0.089528, 0.1426085, 0.1431041], '10': [90836, 0.9222445, 0.0590017, 0.0590017, 0.0825469, 0.0835572], '11': [90836, 0.8944802, 0.0784527, 0.0784527, 0.1154464, 0.1136444], '12': [90836, 0.7304593, 0.1776676, 0.1776676, 0.3060709, 0.3120679], '13': [90836, 0.700284, 0.1935912, 0.1935912, 0.4257665, 0.4293782], 'win': [5750, 0.764, 0.1570863, 0.156989, 0.6123828, 0.6090435]}, 107: {'win': [1314, 0.5730594, 0.2429997, 0.2422532, 0.5477009, 0.5243531], '0': [44453, 0.841743, 0.1257328, 0.1256698, 0.1473302, 0.1577171], '1': [44453, 0.7528626, 0.1749796, 0.1749796, 0.2420599, 0.2500394], '2': [44453, 0.6777045, 0.2088731, 0.2088731, 0.3450513, 0.3592109], '3': [44453, 0.9058556, 0.0790346, 0.0790346, 0.0883885, 0.0940994], '4': [44453, 0.6642071, 0.2136567, 0.2136567, 0.4350415, 0.4315794], '5': [44453, 0.7887657, 0.1502016, 0.1502016, 0.2230673, 0.2213349], '6': [44453, 0.8983196, 0.082076, 0.082076, 0.1056414, 0.1015455], '7': [44453, 0.7578791, 0.1649712, 0.1650344, 0.3169075, 0.3126223], '8': [44453, 0.8143657, 0.1316674, 0.1316674, 0.2010833, 0.1877714], '9': [2266, 0.7436011, 0.1865582, 0.1856707, 0.7774644, 0.7436011], '10': [2266, 0.5728155, 0.243591, 0.2435759, 0.5065714, 0.4602824], '11': [2266, 0.7987643, 0.1569596, 0.1579835, 0.2118575, 0.2012357]}, 108: {'win': [2469, 0.5516403, 0.2471968, 0.2464669, 0.533291, 0.5285541], 'starter': [2469, 0.5621709, 0.2450154, 0.2448708, 0.529103, 0.5285541], '0': [47586, 0.5890598, 0.238964, 0.238964, 0.574757, 0.5694532], '1': [47586, 0.8049636, 0.1537836, 0.1537836, 0.1998928, 0.1950364], '2': [47586, 0.6757029, 0.2146032, 0.2146032, 0.3317104, 0.3240869], '3': [47586, 0.8930988, 0.0940578, 0.0940578, 0.1083875, 0.1069012], '4': [47586, 0.6461564, 0.2243994, 0.2243994, 0.3545597, 0.3550414], '5': [47586, 0.7217249, 0.1982273, 0.1982273, 0.2793642, 0.2782331], '6': [47586, 0.7173118, 0.1970454, 0.1970454, 0.2768601, 0.2831505], '7': [47586, 0.612449, 0.2319694, 0.2319694, 0.5881608, 0.5819359], '8': [4503, 0.7101932, 0.1945648, 0.1945648, 0.684429, 0.6868754], '9': [4503, 0.6733289, 0.2066274, 0.2066274, 0.3724757, 0.3728625], '10': [4503, 0.7286254, 0.1872251, 0.1872251, 0.7114087, 0.7104153], '11': [4503, 0.5876083, 0.2379498, 0.2380007, 0.4255443, 0.4137242]}}
def market97(l,k):
 if k=='win':return 'Home win',1
 if k=='starter':return 'Home win · starters known',1
 j=int(k.split('/')[0])
 if l==103:return stats83[j],int(k.split('/')[1])
 if l in labs89:return stats83[j],levels89[j]
 return (limits91 if l<=102 else targets90 if l==107 else limits92)[j][:2]
def shot97(l,r,h,o):
 props=[]
 if l==103:
  p,snap=r
  if snap:
   for t,(roster,_),listed in snap[1]:
    for n,status,m,count,markets in roster:
     if count<5 or str(status).lower() in ('out','inactive'):continue
     for j,(_,rates) in enumerate(markets):
      for rate in rates:
       v,q=rate.split()
       props.append([int(t==o),norm78(n),str(j)+'/'+v.rstrip('+'),float(q.rstrip('%'))/100])
 else:
  if l==108:p,rows=r['team'][0],r['players']
  elif l<=102:p,rows=r[0][0],r[1]
  else:p,rows=r[0],r[3]
  for v in rows:
   side=v[0] if l==108 else int(v[0]==o) if l in labs89 else int(v[0]=='A')
   for j,q in (enumerate(v[-1]) if l in labs89 else v[-1]):props.append([side,str(v[1]),str(j),q])
 return [p,props]
def tilt97(p,z):
 if p<=0 or p>=1:return p
 return sigmoid(math.log(p/(1-p))+max(-.4,min(.4,z)))
def trial97(c,l,day,h,o,late,removed,weather,known):
 # Experimental, saved before tip. No result joins here.
 d=datetime.date.fromisoformat(str(day));rows=[]
 with closing(sqlite3.connect('file:atlas.sqlite?mode=ro',uri=True,timeout=1)) as db:
  for date,a,b,x,y in db.execute('select day,home,away,h,a from games where league=? and day>=? and day<? and h is not null and a is not null',(l,str(d-datetime.timedelta(days=90)),str(day))):
   rows.append((date,club92(a) if l==108 else a,club92(b) if l==108 else b,x,y))
 if l==108:
  for date,raw in c.execute("select day,body from mlb92 where day>=? and day<?",(max('2027-01-01',str(d-datetime.timedelta(days=90))),str(day))):rows.append((date,*json.loads(raw)[:4]))
 rows.sort(reverse=True);avg=sum(x+y for _,_,_,x,y in rows)/max(1,2*len(rows))
 fatigue=[];allowed=[];loss=[];notes=[]
 for s,t in enumerate((h,o)):
  hist=[((d-datetime.date.fromisoformat(date)).days,a,y if a==t else x) for date,a,b,x,y in rows if t in (a,b)][:10]
  load=sum(age<=7 for age,_,_ in hist)
  road=bool(hist and hist[0][1]!=h and hist[0][0]<=3)
  fatigue.append(.025*load+.06*bool(hist and hist[0][0]==1)+.035*road)
  allowed.append(max(-.16,min(.16,sum(v-avg for _,_,v in hist)/((len(hist)+8)*avg))) if avg and len(hist)>=4 else 0)
  # Use projected threshold chances as role proxies. Credit next eligible replacement in that category.
  def depth(items):
   out={}
   for side,pid,k,p in items:
    if side!=s:continue
    label=market97(l,k)[0]
    out[label,pid]=max(out.get((label,pid),0),p)
   return out
  left=depth(late[1]);gone=depth(removed)
  def cost(label,p):
   other=sorted([q for (key,_),q in left.items() if key==label],reverse=True)
   return max(0,p-(other[len(other)//2] if other else .4))
  loss.append(min(.25,.25*sum(max(cost(label,p) for (label,i),p in gone.items() if i==pid) for pid in {i for _,i in gone})))
  notes.append(f'{t} · {load} games in 7d'+(' · venue change' if road else '') if hist else t+' · history unavailable')
 wind=0
 import re
 match=re.search(r'(\d+)\s*mph',weather,re.I)
 if match and not any(k in weather.lower() for k in ('dome','closed','indoor')):wind=min(.16,.01*max(0,int(match[1])-12))
 adj=fatigue[1]-fatigue[0]+loss[1]-loss[0]+.65*(allowed[1]-allowed[0])
 p=tilt97(late[0],adj);props=[]
 for s,pid,k,q in late[1]:
  z=.45*allowed[1-s]+.45*loss[s]-.25*fatigue[s]
  if (s,pid) in known and l!=107:z+=.08
  if l<=102 and int(k) in (0,1,2,5,6,7):z-=wind
  props.append([s,pid,k,tilt97(q,z)])
 return [p,props],' / '.join(notes)+(' · '+weather if weather else '')
# Local residual calibration. One capped training contribution per player/stat/game.
class Learn102:
 def __init__(self):
  self.bins=collections.defaultdict(lambda:[0.,0.,0])
  self.days=collections.defaultdict(dict)
 def weight(self,key,d,prior):
  s,n,last=self.bins.get(key,(0,0,d))
  age=2**(-max(0,d-last)/120)
  return s*age/(prior+n*age)
 def features(self,k,who,opp,p):
  return [((k,'all'),1.,60),((k,'slope'),2*p-1,90),((k,'id',who),1.,35),((k,'opp',opp),-1. if k=='Winner' else 1.,65)]
 def candidate(self,d,k,who,opp,p):
  z=sum(x*self.weight(key,d,b) for key,x,b in self.features(k,who,opp,p))
  return p if p<=0 or p>=1 else sigmoid(math.log(p/(1-p))+max(-.28,min(.28,3*z)))
 def update(self,d,records):
  # Score all games from this date before updating any coefficients.
  groups=collections.defaultdict(list);scores=collections.defaultdict(list)
  for uid,k,who,opp,p,q,y in records:
   groups[uid,k,who,opp].append((p,y))
   if q is None:continue
   scores[k,uid].append(((p-y)**2-(q-y)**2,int((p>=.5)==y),int((q>=.5)==y)))
  for (_,k,who,opp),items in groups.items():
   p=sum(a for a,b in items)/len(items);y=sum(b for a,b in items)/len(items)
   err=max(-.75,min(.75,y-p))
   for key,x,_ in self.features(k,who,opp,p):
    s,n,last=self.bins[key];age=2**(-max(0,d-last)/120)
    self.bins[key]=[s*age+x*err,n*age+x*x,d]
  for (k,uid),items in scores.items():
   a=self.days[k].setdefault(d,[0,0.,0,0,0])
   a[0]+=1;a[1]+=sum(x[0] for x in items)/len(items)
   a[2]+=sum(x[1] for x in items);a[3]+=sum(x[2] for x in items);a[4]+=len(items)
 def test(self,k,d):
  days=[v for day,v in self.days.get(k,{}).items() if d-365<=day<d]
  games,gain,a,b,n=map(sum,zip(*days)) if days else (0,0,0,0,0)
  diff=gain/max(1,games)
  se=math.sqrt(sum((v[1]-diff*v[0])**2 for v in days)*len(days)/max(1,len(days)-1))/max(1,games)
  recent=days[-15:]
  ok=games>=250 and len(days)>=40 and diff>3.5*se and b>=a and sum(v[1] for v in recent)>0 and sum(v[3]-v[2] for v in recent)>=0
  return [ok,games,len(days),diff,a,b,n]
models102={}
reviews103={}
def records102(l,h,o,late):
 yield 'Winner',h,o,late[0],None
 for (s,i,k),p in {(s,i,k):p for s,i,k,p in late[1]}.items():
  yield market97(l,k)[0],str(i),(h,o)[1-s],p,(s,i,k)
def freeze102(c,l,u,d,h,o,late):
 try:
  day=datetime.date.fromisoformat(str(d)).toordinal()
  loaded=models102.get(l)
  if not loaded or loaded[0]!=day:return
  _,model,tests=loaded
  values=[];active=[]
  for k,who,opp,p,key in records102(l,h,o,late):
   q=model.candidate(day,k,who,opp,p)
   if tests.get(k,[False])[0]:active.append(k)
   values.append(q)
  # Nested thresholds must have non-increasing chances.
  limits={}
  for j,(k,who,opp,p,key) in enumerate(records102(l,h,o,late)):
   if key:
    s,i,line=key
    limits.setdefault((s,i,k),[]).append((market97(l,line)[1],j))
  for items in limits.values():
   cap=1
   for n,j in sorted(items):values[j]=cap=min(cap,values[j])
  # Do not combine separately promoted markets if the selected lines conflict.
  grouped=collections.defaultdict(list)
  for j,(k,who,opp,p,key) in enumerate(records102(l,h,o,late)):
   if key:
    side,i,line=key
    grouped[side,i].append((int(line.split('/')[0]),market97(l,line)[1],k,p,values[j]))
  enabled=set(active)
  while enabled:
   blocked=set()
   for items in grouped.values():
    for a,b in edges103(l,tuple(r[:2] for r in items)):
     _,_,left,p,q=items[a];_,_,right,r,t=items[b]
     if (q if left in enabled else p)>(t if right in enabled else r)+1e-9:blocked.update((left,right))
   if not blocked.intersection(enabled):break
   enabled.difference_update(blocked)
  active=sorted(enabled)
  pair=getattr(local96,'power103',None)
  if pair and pair[:5]==(l,str(d),h,o,late[0]):
   prior=values[0] if 'Winner' in active else late[0]
   approved=reviews103.get('date')==day and reviews103.get(l,[False])[0]
   c.execute('insert or ignore into power103 values(?,?,?,?,?)',(l,u,prior,pair[5],int(approved)))
  c.execute('insert or ignore into trial102 values(?,?,?,?)',(l,u,json.dumps(values),json.dumps(sorted(set(active)))))
 except Exception as ex:log97(ex)
def result102(c,l,u,d,obs,x,y):
 row=c.execute('select data from audit97 where l=? and u=?',(l,u)).fetchone()
 if not row:return
 props=json.loads(row[0])[1][1]
 actual=[None if x==y else int(x>y)]
 for s,i,k in dict.fromkeys((s,i,k) for s,i,k,p in props):
  v=obs.get((s,i));j=int(k.split('/')[0])
  actual.append(None if v is None or v[j] is None else int(v[j]>=market97(l,k)[1]))
 c.execute('insert or ignore into outcomes102 values(?,?,?,?)',(l,u,str(today83()),json.dumps(actual)))
def train102(c,db):
 today=today83();d=today.toordinal()
 # Historical snapshots seed the model, but do not count as prospective trials.
 missing=list(c.execute("""select a.l,a.u,a.d,a.h,a.o from audit97 a left join outcomes102 r on a.l=r.l and a.u=r.u
 where a.result is not null and r.u is null and a.d>=? order by a.d desc limit 60""",(str(today-datetime.timedelta(days=365)),)))
 for l,u,date,h,o in missing:
  try:
   z=actual97(db,c,l,u,date,h,o)
   if z:
    with c:result102(c,l,u,date,z[2],z[0],z[1])
  except Exception as ex:log97(ex)
 if reviews103.get('date')!=d:
  reviews103.update(compare103(c));reviews103['date']=d
 for l in titles96:
  if models102.get(l,(0,))[0]==d:continue
  m=Learn102();count=0
  rows=c.execute("""select a.d,a.u,a.h,a.o,a.data,r.outcome,t.chances from audit97 a join outcomes102 r on a.l=r.l and a.u=r.u
 left join trial102 t on a.l=t.l and a.u=t.u where a.l=? and a.d>=? and a.d<? and r.observed<? order by a.d,a.u""",(l,str(today-datetime.timedelta(days=365)),str(today),str(today)))
  for day,block in itertools.groupby(rows,key=lambda r:r[0]):
   rec=[]
   for _,u,h,o,data,actual,chances in block:
    items=list(records102(l,h,o,json.loads(data)[1]));ys=json.loads(actual)
    qs=json.loads(chances) if chances else [None]*len(items)
    if len(items)!=len(ys) or len(items)!=len(qs):continue
    count+=1
    for (k,who,opp,p,key),q,y in zip(items,qs,ys):
     if y!=None:rec.append((u,k,who,opp,p,q,y))
   m.update(datetime.date.fromisoformat(day).toordinal(),rec)
  tests={k:m.test(k,d) for k in m.days}
  with c:c.execute('insert or replace into runs102 values(?,?,?,?)',(l,str(today),count,json.dumps(tests)))
  models102[l]=(d,m,tests)
high103={0: (6576, 0, 0), 100: (268, 0, 0), 101: (949, 113, 110), 102: (676, 19, 19), 103: (1307, 3, 3), 104: (354, 0, 0), 105: (5843, 457, 453), 106: (5750, 878, 868), 107: (1399, 0, 0), 108: (2469, 0, 0), 109: (2469, 0, 0)}
def stats103(items):
 n=len(items);correct=sum(items)
 if not n:return '—'
 p=correct/n;v=1.96**2
 low=(p+v/2/n-1.96*math.sqrt(p*(1-p)/n+v/(4*n*n)))/(1+v/n)
 return f'{correct:,}/{n:,} · {p:.1%} (lower bound {max(low,0):.1%})'
def confidence103(c):
 rows=[];observed=collections.defaultdict(list)
 for l,base,raw,active,outcome,power in c.execute("""select a.l,a.data,t.chances,t.active,r.outcome,case when p.chosen=1 then p.prob end from trial102 t join audit97 a on a.l=t.l and a.u=t.u join outcomes102 r on a.l=r.l and a.u=r.u left join power103 p on p.l=a.l and p.u=a.u where a.d>=?""",(str(today83()-datetime.timedelta(days=365)),)):
  y=json.loads(outcome)[0]
  if y is None:continue
  p=power if power!=None else json.loads(raw)[0] if 'Winner' in json.loads(active) else json.loads(base)[1][0]
  observed[l].append((int((p>=.5)==y),max(p,1-p)))
 def row(title,full,high):
  return [title,full,stats103(high),f'{len(high)/full:.1%}' if full else '—']
 for l in titles96:
  items=observed[l];rows.append(row(titles96[l],len(items),[v for v,p in items if p>=.95]))
 head=['League','All graded','Correct at 95%+','Share qualifying']
 out='<h2>High confidence check</h2><p>Selected winners over the last 365 days. A 95% forecast can still lose. The lower bound is the low end of a 95% Wilson interval, an approximation that assumes independent games. A dash means no qualifying predictions.</p>'+table(head,rows)
 examples=[]
 for l,(n,count,right) in high103.items():
  title='Soccer' if l==0 else 'MLB · starters known' if l==109 else 'MLB · no starters' if l==108 else titles96[l]
  examples.append(row(title,n,[1]*right+[0]*(count-right)))
 return out+'<details><summary>Historical comparison · 2026</summary><p>Baseline replay on the same samples as the team strength experiment. The two MLB scenarios overlap. No live forecasts are included here.</p>'+table(head,examples)+'</details>'

def center102(c):
 out='<small>Model monitoring</small><h1>Learning Center</h1><p>Daily review while monitoring is on. Training uses up to 365 days of saved finals observed before today. Older examples lose half their weight every 120 days. The comparison only counts challengers saved before play.</p>'
 rows=[];details=''
 for l,title in titles96.items():
  r=c.execute('select day,n,tests from runs102 where l=? order by day desc limit 1',(l,)).fetchone()
  tests=json.loads(r[2]) if r else {}
  n=c.execute('select count(*) from trial102 where l=?',(l,)).fetchone()[0]
  active=[k for k,v in tests.items() if v[0]]
  rows.append([f'<a href="?props101={l}">{e(title)}</a>',r[0] if r else 'Waiting',r[1] if r else 0,n,e(', '.join(active) or 'Original')])
  if tests:
   report=[]
   for k,(ok,g,days,gain,a,b,total) in sorted(tests.items()):
    report.append([e(k),g,days,total,f'{a/total:.2%}',f'{b/total:.2%}',f'{gain:+.5f}','Adaptive' if ok else 'Original'])
   details+='<details><summary>'+e(title)+' · paired tests</summary>'+table(['Stat','Games','Dates','Lines','Original','Trial','Brier gain','Selection'],report)+'</details>'
 out+=table(['League','Last review','Training games','Trials saved','Selected adjustments'],rows)
 out+='<p>Each stat needs at least 250 paired games and 40 dates, a Brier gain above 3.5 date-grouped standard errors and no accuracy decline. The last 15 dates must also favor the adjustment on Brier without lower accuracy. Failing a check restores the original for new selections. Scores are estimates. Positive gain is better.</p>'+details
 out+=trialreport103()+forward103(c)+confidence103(c)
 out+='<h2>Selected final forecasts</h2><p>Game cards retain the original model. The selection below uses only adjustments approved at capture. See Prop results for selected player lines.</p>'
 games=[]
 for uid,l,h,o,d,data,qs,active,obs in c.execute("""select a.u,a.l,a.h,a.o,a.d,a.data,t.chances,t.active,r.outcome from trial102 t join audit97 a on a.l=t.l and a.u=t.u left join outcomes102 r on a.l=r.l and a.u=r.u order by a.start desc limit 100"""):
  p=json.loads(data)[1][0];use='Winner' in json.loads(active);v=json.loads(qs)[0] if use else p
  selected=c.execute('select prob from power103 where l=? and u=? and chosen=1',(l,uid)).fetchone()
  if selected:v=selected[0]
  y=json.loads(obs)[0] if obs else None
  games.append([e(d),e(titles96[l]),e(o+' at '+h),e(h if v>=.5 else o),f'{max(v,1-v):.1%}','Team strength' if selected else 'Adaptive' if use else 'Original',('Correct' if (v>=.5)==y else 'Missed') if y!=None else 'Tie' if obs else 'Pending'])
 out+=table(['Date','League','Match','Selection','Chance','Method','Result'],games) if games else '<p>Waiting for new final checks.</p>'
 return out+'<h2>Soccer</h2><p>Open a domestic league to compare ordinary form against form with extreme goal counts capped. Soccer tests are historical and separate from two-way winner tests.</p><a href="?soccer98=all">Soccer Lab</a>'

def capture97(c,l,u,start,day,h,o,body,old=None,removed=(),weather='',known=()):
 try:
  cut=parse83(start)-datetime.timedelta(seconds=300)
  early=None
  if l==103:
   row=c.execute('select raw,stamp from card83 where uid=? and start=? order by stamp desc limit 1',(u,start)).fetchone()
   if not row or parse83(row[1])<cut:return
   late=shot97(l,[row[0],body],h,o)
   first=c.execute('select raw,stamp from card83 where uid=? and start=? order by stamp limit 1',(u,start)).fetchone()
   adv=c.execute('select prob,created from nba_forecast21 where uid=? and start=? order by created limit 1',(u,start)).fetchone()
   if adv and parse83(adv[1])<cut:first=adv
   snap=c.execute('select payload,stamp from props80 where uid=? order by stamp limit 1',(u,)).fetchone()
   if first and parse83(first[1])<cut:early=shot97(l,[first[0],json.loads(snap[0]) if snap and parse83(snap[1])<cut else None],h,o)
  else:
   late=shot97(l,body,h,o)
   if l==108:
    old=c.execute('select stamp,raw from first92 where uid=?',(u,)).fetchone() or old
    weather=body.get('weather','')
   if old and parse83(old[0])<cut:early=shot97(l,json.loads(old[1]),h,o)
  try:trial,note=trial97(c,l,day,h,o,late,removed,weather,known)
  except Exception as ex:trial=None;note='Context unavailable · '+str(ex)[:80]
  if known:note+=' · '+str(len(known))+' listed starters'
  stamp=utc83()
  if cut<=stamp<parse83(start):
   inserted=c.execute('insert or ignore into audit97 values(?,?,?,?,?,?,?,?,?,null)',(l,u,str(day),start,h,o,stamp.isoformat(),json.dumps([early,late,trial]),note))
   if inserted.rowcount:freeze102(c,l,u,day,h,o,late)
   pair=getattr(local96,'pair99',None)
   if pair and pair[:4]==(l,str(day),h,o) and late[0] in pair[4:]:
    c.execute('insert or ignore into pairs99 values(?,?,?,?,?,null)',(l,u,stamp.isoformat(),pair[4],pair[5]))
 except Exception as ex:log97(ex)
def log97(ex):
 try:
  with open('final-check.log','a') as f:f.write(str(utc83())+' audit · '+str(ex)[:150]+'\n')
 except OSError:pass
def actual97(db,c,l,u,d,h,o):
 obs={}
 if l==103:
  row=c.execute('select body from finals83 where uid=? and day=?',(u,d)).fetchone()
  if not row:return
  b=json.loads(row[0]);x,y=b['score']
  for s,t in enumerate((h,o)):
   for pid,v in b['teams'][t].items():obs[s,pid]=v[1]
 elif l==108:
  row=c.execute('select body from mlb92 where uid=? and day=?',(u,d)).fetchone()
  if not row:return
  a,b,x,y,park,boxes=json.loads(row[0])
  if (h,o)!=(a,b):return
  for s,box in enumerate(boxes):
   for pid,v in box.items():obs[s,pid]=[v[1+int(j>=8)][idx] if v[1+int(j>=8)] else None for j,(_,_,idx) in enumerate(limits92)]
 else:
  if not c.execute('select 1 from forecasts89 where league=? and uid=? and result is not null',(l,u)).fetchone():return
  rows=list(db.execute('select id,h,a,source from games where league=? and day=? and home=? and away=?',(l,d,h,o)))
  if l>=104:rows=[r for r in rows if (r[3] or '').split()[-1:]==[u]]
  if len(rows)!=1:return
  i,x,y,_=rows[0]
  if l<=102:
   for side,box in parts91(db,i).items():
    if len(box)>=4:
     for pid,v in box.items():obs[int(side=='A'),str(pid)]=v[1]
  elif l==107:
   for side,pid,n,gk,z in parts90(db,i):obs[int(side=='A'),pid]=z[1]
  else:
   for side,pid,z in db.execute('select side,player_id,stats from player_stats where game=?',(i,)):
    try:
     z=json.loads(z)
     if float(z['Min'])>0:obs[int(side=='A'),str(pid)]=marks83([int(float(z[k])) for k in ('PTS','REB','AST','3PM','STL','BLK','TO')])
    except (ValueError,TypeError,KeyError):pass
   for s,score in enumerate((x,y)):
    if sum(v[0] for (side,_),v in obs.items() if side==s)!=score:obs={k:v for k,v in obs.items() if k[0]!=s}
 return x,y,obs
def grade97(db,c):
 for l,u,d,h,o,data in list(c.execute('select l,u,d,h,o,data from audit97 where result is null')):
  try:
   z=actual97(db,c,l,u,d,h,o)
   if not z:continue
   x,y,obs=z;early,late,trial=json.loads(data)
   def index(r):return {(s,i,k):p for s,i,k,p in r[1]} if r else {}
   a,b,t=map(index,(early,late,trial));scores=collections.defaultdict(lambda:[0]*10)
   def add(k,p,q,r,v):
    z=scores[k];err=(q-v)**2
    z[0]+=1;z[1]+=err;z[2]+=int((q>=.5)==v)
    if p!=None:z[3]+=1;z[4]+=(p-v)**2;z[5]+=err
    if r!=None:z[6]+=1;z[7]+=(r-v)**2;z[8]+=err
   if x!=y:
    add('win',early[0] if early else None,late[0],trial[0] if trial else None,x>y)
    fav=max(late[0],1-late[0])
    band=scores['band'+str(min(9,int(fav*10)))];band[0]=1;band[1]=fav;band[2]=int((late[0]>=.5)==(x>y))
   for key,q in b.items():
    s,i,k=key;v=obs.get((s,i));j=int(k.split('/')[0])
    if v is None or v[j] is None:scores[k][9]+=1;continue
    add(k,a.get(key),q,t.get(key),v[j]>=market97(l,k)[1])
   with c:
    result102(c,l,u,d,obs,x,y)
    if x!=y:c.execute('update pairs99 set y=? where l=? and u=?',(int(x>y),l,u))
    c.execute('update audit97 set result=? where l=? and u=? and result is null',(json.dumps(scores),l,u))
  except Exception as ex:log97(ex)
def loop97():
 while True:
  try:
   if not off83.exists() and not monitor.pause.is_set():
    with closing(store83()) as c,closing(sqlite3.connect('file:atlas.sqlite?mode=ro',uri=True)) as db:
     grade97(db,c);train102(c,db)
  except Exception as ex:log97(ex)
  time.sleep(120)
def report101(db,c,l,q):
 days=[d for d, in c.execute('select distinct d from audit97 where l=? order by d desc',(l,))]
 tabs=tabs96(l,today83())
 for code in titles96:
  dest='nbalab='+str(today83()) if code==103 else 'lab96='+str(code)+'&amp;date='+str(today83())
  tabs=tabs.replace('href="?'+dest+'"','href="?props101='+str(code)+'"')
 tabs=tabs.replace('href="?props101='+str(l)+'">Prop results','href="?'+('nbalab='+str(today83()) if l==103 else 'lab96='+str(l))+'">Back to forecasts')
 out=tabs+'<h2>'+e(titles96[l])+' · Player prop results</h2>'
 if not days:return out+'<p>No final snapshots yet. Leave monitoring enabled and Atlas open during the five minutes before game time.</p>'
 d=q.get('day') if q.get('day') in days else days[0]
 rows=[];issues=empty=0
 for u,h,o,data in c.execute('select u,h,o,data from audit97 where l=? and d=? order by start desc',(l,d)):
  try:
   props={(s,i,k):p for s,i,k,p in json.loads(data)[1][1]}
   if not props:empty+=1;continue
   names={}
   if l==103:
    if c.execute("select 1 from sqlite_master where name='props80'").fetchone():
     row=c.execute('select payload from props80 where uid=? order by stamp desc limit 1',(u,)).fetchone()
     if row:
      for team,(players,_),_ in json.loads(row[0])[1]:
       for player in players:names[int(team==o),norm78(player[0])]=player[0]
    row=c.execute('select body from finals83 where uid=? and day=?',(u,d)).fetchone()
    if row:
     teams=json.loads(row[0])['teams']
     for s,t in enumerate((h,o)):
      for i,v in teams[t].items():names[s,i]=v[0]
   else:
    row=c.execute('select raw from forecasts89 where league=? and uid=?',(l,u)).fetchone()
    if row:
     raw=json.loads(row[0])
     for v in (raw['players'] if l==108 else raw[1] if l<=102 else raw[3]):
      side=v[0] if l==108 else int(v[0]==o) if l in labs89 else int(v[0]=='A')
      names[side,str(v[1])]=v[2]
   result=actual97(db,c,l,u,d,h,o)
   obs=result[2] if result else {}
   game=[]
   trial=c.execute('select chances,active from trial102 where l=? and u=?',(l,u)).fetchone() if q.get('model')=='Selected' else None
   chances,active=map(json.loads,trial) if trial else ([],[])
   for idx,((s,i,k),p) in enumerate(props.items(),1):
    stat,n=market97(l,k);j=int(k.split('/')[0]);v=obs.get((s,i))
    original=p
    chosen=stat in active and idx<len(chances)
    if chosen:p=chances[idx]
    actual=v[j] if v and j<len(v) else None
    status=('Correct' if (p>=.5)==(actual>=n) else 'Missed') if actual is not None else 'Unscored' if result else 'Pending'
    game.append((names.get((s,i),i),(h,o)[s],o+' at '+h,stat,n,p,actual,status,original,chosen))
   rows.extend(game)
  except Exception as ex:issues+=1;log97(ex)
 def select(key,options):
  return '<select aria-label="'+key+'" name="'+key+'">'+''.join('<option'+(' selected' if q.get(key)==x else '')+'>'+e(x)+'</option>' for x in options)+'</select>'
 stats=sorted({r[3] for r in rows})
 term=q.get('player','').strip()[:90]
 out+='<form method="get"><input type="hidden" name="props101" value="'+str(l)+'">'+select('day',days)+select('model',['Original','Selected'])+select('stat',['All stats']+stats)+select('call',['Both calls','Yes','No'])+'<input type="search" name="player" placeholder="Player or team" aria-label="Player or team" value="'+e(term)+'"><button>Apply</button><a href="?props101='+str(l)+'">Reset</a></form>'
 if issues:out+=f'<p>{issues} games could not be read. See final-check.log.</p>'
 if empty:out+=f'<p>{empty} games had no saved player lines.</p>'
 rows=[r for r in rows if (q.get('stat') not in stats or r[3]==q['stat']) and (q.get('call') not in ('Yes','No') or (r[5]>=.5)==(q['call']=='Yes')) and term.casefold() in (str(r[0])+' '+r[1]).casefold()]
 graded=[r for r in rows if r[6]!=None];total=len(graded);hits=sum(r[7]=='Correct' for r in graded)
 cards=[('Correct',f'{hits:,} / {total:,}'),('Accuracy',f'{hits/total:.1%}' if total else '—'),('Pending',sum(r[7]=='Pending' for r in rows)),('Unscored',sum(r[7]=='Unscored' for r in rows))]
 out+='<div class="numbers100">'+''.join('<div><small>'+k+'</small>'+str(v)+'</div>' for k,v in cards)+'</div>'
 out+='<p>Final five-minute snapshots. Selected uses approved adjustments where available and the original otherwise. Yes means at least a 50% chance of reaching the target. Pending games await a verified result. Missing player stats stay unscored. Each threshold counts separately.</p>'
 if not rows:return out+'<p>No matching player lines.</p>'
 if total:
  breakdown=[]
  for side in [True,False]:
   subset=[r for r in graded if (r[5]>=.5)==side]
   if not subset:continue
   right=sum(r[7]=='Correct' for r in subset)
   breakdown.append(['Yes' if side else 'No',len(subset),right,f'{right/len(subset):.1%}',f'{mean(r[5] if side else 1-r[5] for r in subset):.1%}'])
  out+='<h3>Accuracy by call</h3>'+table(['Call','Graded','Correct','Accuracy','Mean confidence'],breakdown)
  high=[]
  for side in [True,False]:
   lines=[r for r in graded if (r[5]>=.5)==side]
   selected=[r for r in lines if (r[5] if side else 1-r[5])>=.95-1e-10]
   hits=sum(r[7]=='Correct' for r in selected)
   high.append(['Yes' if side else 'No',len(lines),len(selected),f'{hits}/{len(selected)} · {hits/len(selected):.1%}' if selected else '—',f'{len(selected)/len(lines):.1%}' if lines else '—'])
  out+='<details><summary>Calls at 95% confidence or higher</summary>'+table(['Call','All graded','Qualifying','Correct','Share qualifying'],high)+'</details>'
  out+='<p>A correct No means the player fell short. Rare targets can inflate overall accuracy. Multiple lines for the same player are related.</p>'
  out+='<details><summary>How often did players reach the target?</summary><div><table><tr><th>Chance</th><th>Lines</th><th>Mean forecast</th><th>Reached</th></tr>'
  for b in range(10):
   group=[r for r in graded if min(9,int(r[5]*10))==b]
   if group:out+=f'<tr><td>{b*10}–{b*10+10}%</td><td>{len(group)}</td><td>{sum(r[5] for r in group)/len(group):.1%}</td><td>{sum(r[6]>=r[4] for r in group)/len(group):.1%}</td></tr>'
  out+='</table></div></details>'
 out+='<p>Table search only changes visible rows. Use Apply above to recalculate totals.</p><div><table><thead><tr><th>Player</th><th>Result</th><th>Target</th><th>Actual</th><th>Call</th><th>Chance of Yes</th><th>Method</th><th>Matchup</th></tr></thead><tbody>'
 for name,team,match,stat,n,p,actual,status,original,chosen in rows:
  color={'Correct':'#65ebc3','Missed':'#ffa596'}.get(status,'#adbdcc')
  method=f'Adaptive · original {original:.1%}' if chosen else 'Original'
  call='Yes' if p>=.5 else 'No'
  out+=f'<tr><td>{e(name)}<small>{e(team)}</small></td><td style="color:{color}">{status}</td><td>{e(stat)} {n}+</td><td>{e(actual)}</td><td>{call}</td><td>{p:.1%}</td><td>{method}</td><td>{e(match)}</td></tr>'
 return out+'</tbody></table></div>'

def panel97(c,l):
 def label(k):
  name,n=market97(l,k)
  return name if k in ('win','starter') else name+' '+str(n)+'+'
 def table(head,rows):
  return '<div style="overflow:auto"><table style="white-space:nowrap"><thead><tr>'+''.join('<th>'+e(v)+'</th>' for v in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+e(v)+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table></div>'
 out=tabs96(l,today83())+'<h2>'+titles96[l]+' · Engine report</h2>'
 out+=summary99(l)+paired99(c,l)
 hist=tests97[l];n,acc,base,*_=hist['win']
 out+='<details><summary>Inputs tested for this league</summary><p>Opponent-adjusted scoring margins, fast and slow strength ratings, recent schedule, rest, home and away performance, scoring variance and '+({100:'passing and rushing production',101:'division and neutral venue',102:'division, venue and offensive efficiency',103:'shooting, turnovers, rebounding and assists',104:'team scoring and form',105:'shot efficiency, turnovers, free throws, rebounds and assists',106:'shot efficiency, turnovers, free throws, rebounds and assists',107:'shot volume and shot differential',108:'batting production and strikeouts'}[l])+'. The comparison uses completed games before each date. Missing information limits coverage. A retained model keeps the challenger separate.</p></details>'
 out+='<p>Lower Brier scores mean better probabilities. A 70% forecast should hit around 70 times in 100 similar cases. Thresholds for the same player overlap.</p>'
 totals=collections.defaultdict(lambda:[0]*10);count=done=0;recent=[]
 for d,h,o,stamp,note,result in c.execute('select d,h,o,stamp,note,result from audit97 where l=? order by stamp desc',(l,)):
  count+=1
  if len(recent)<8:recent.append([d,o+' at '+h,labclock(stamp),note])
  if not result:continue
  done+=1
  for k,v in json.loads(result).items():totals[k]=[a+b for a,b in zip(totals[k],v)]
 out+=f'<h3>Live validation</h3><p>{done:,} graded · {count-done:,} awaiting results · {count:,} captured in the final five minutes since installation</p>'
 bands=[]
 for k in sorted(list(totals)):
  if k.startswith('band'):
   n,f,h=totals.pop(k)[:3];b=int(k[4:])*10
   bands.append([f'{b}–{b+10}%',n,f'{f/n:.1%}',f'{h/n:.1%}'])
 if bands:out+='<details><summary>Final winner confidence</summary>'+table(['Band','Games','Predicted','Observed'],bands)+'</details>'
 rows=[]
 for k,(n,q,hit,m,a,b,r,t,f,skip) in totals.items():
  pair=lambda x,y,z:f'{x/z:.4f} → {y/z:.4f}' if z else '—'
  rows.append([label(k),n,f'{hit/n:.1%}' if n else '—',m,pair(a,b,m),r,pair(f,t,r),skip])
 if rows:out+=table(['Forecast','Graded','Correct','Pairs','Early → final','Tests','Final → trial','Unscored'],rows)
 else:out+='<p>Waiting for completed games. Leave Atlas open with monitoring enabled for the final check.</p>'
 out+='<p>Each comparison uses only shared outcomes. Unscored counts final props with missing player results. Ties are excluded from winners. The separate trial uses recent opponent scoring allowed, rest, a venue-change proxy and projected depth after reported absences where available. Listed college and WNBA starters get a trial role adjustment where reported. Football wind adjustments require explicit mph. NBA already uses rotation reports. The trial does not change displayed picks.</p>'
 if recent:out+='<details><summary>Recent checks</summary>'+table(['Date','Matchup','Captured','Trial inputs'],recent)+'</details>'
 out+='<h3>Earlier calibration study · 2026 · version 9.0</h3><p>Prior games supply form. Calibration was selected on available 2025 dates and screened on 2026 results. These dates may overlap earlier model tuning. This is not an independent live test. Injury and lineup history is incomplete. MLB starter tests and props assume known starters. NBA prop history starts in the second half of 2025.</p>'
 rows=[]
 for k,(n,acc,base,test,p,y) in hist.items():
  rows.append([label(k),f'{n:,}',f'{p:.1%}',f'{y:.1%}',f'{base:.5f}',f'{test:.5f}','Adjusted' if k in cal97[l] else 'Original'])
 return out+table(['Market','Cases','Mean forecast','Observed','Original','Trial','In use'],rows)+'<p>Related lines were tested together. A change required at least 200 cases across 20 dates and a Brier improvement greater than 2.58 date-grouped standard errors. Multiple markets were screened, so future performance can differ.</p>'
def starters97(l,u,h,o,start):
 known=set()
 if not str(u).isdigit() or (parse83(start)-utc83()).total_seconds()<15:return known
 try:
  if l in labs89 or l in (101,102):
   url='https://site.api.espn.com/apis/site/v2/sports/'+paths96[l]+'/summary?event='+str(u)
   with urllib.request.urlopen(url,timeout=2) as f:b=json.loads(f.read(4000000))
   ev=b['header']['competitions'][0]
   if str(ev['id'])!=str(u) or ev['status']['type']['state']!='pre' or parse83(ev['date'])!=parse83(start):return known
   for group in b.get('boxscore',{}).get('players',[]):
    t=group['team']['displayName']
    if t not in (h,o):continue
    for block in group.get('statistics',[]):
     for p in block.get('athletes',[]):
      if p.get('starter') is True and not p.get('didNotPlay'):known.add((int(t==o),str(p['athlete']['id'])))
  elif l==107:
   with urllib.request.urlopen('https://api-web.nhle.com/v1/gamecenter/'+str(u)+'/boxscore',timeout=2) as f:b=json.loads(f.read(2000000))
   if str(b['id'])!=str(u) or b['gameState'] not in ('PRE','FUT') or parse83(b['startTimeUTC'])!=parse83(start):return known
   for s,side in enumerate(('homeTeam','awayTeam')):
    if b[side]['abbrev']!=(h,o)[s]:continue
    for g in b['playerByGameStats'][side]['goalies']:
     if g.get('starter') is True:known.add((s,str(g['playerId'])))
 except Exception:pass
 return known

class App(BaseHTTPRequestHandler):
 def reply(self,b,t='text/html; charset=utf-8'):
  self.send_response(200);self.send_header('Content-Type',t);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def do_POST(self):
  if self.path=='/phone':
   if self.headers.get('Host')!='127.0.0.1:'+str(self.server.server_port) or self.client_address[0]!='127.0.0.1':return self.send_error(403)
   params=parse_qs(self.rfile.read(min(1024,int(self.headers.get('Content-Length',0)))).decode())
   if params.get('token')!=[monitor.token]:return self.send_error(403)
   if params.get('mode')==['on']:
    phone_flag.touch();phone_start()
   else:phone_flag.unlink(missing_ok=True);phone_stop()
   self.send_response(303);self.send_header('Location','/?phone=1');self.end_headers();return
  if self.path not in ('/check','/software','/pin') or self.headers.get('Host')!='127.0.0.1:'+str(self.server.server_port):return self.send_error(403)
  q=parse_qs(self.rfile.read(min(4096,int(self.headers.get('Content-Length',0)))).decode())
  if q.get('token')!=[monitor.token]:return self.send_error(403)
  if self.path=='/pin':
   k=q.get('key',[''])[0];n=q.get('name',[''])[0][:200]
   if not re.fullmatch('[a-z]{2,10}:[0-9]{1,14}',k) or not n:return self.send_error(400)
   saved()
   with closing(sqlite3.connect('watch.sqlite')) as db,db:
    if q.get('save')==['1']:db.execute('insert or replace into pins values(?,?)',(k,n))
    else:db.execute('delete from pins where k=?',(k,))
   return self.reply(b'ok')
  v=q.get('action',[''])[0]
  if v in ('start93','pause93'):
   if v=='start93':flag93.touch()
   else:flag93.unlink(missing_ok=True)
   self.send_response(303);self.send_header('Location','/?soccer93=all');self.end_headers();return
  if re.fullmatch('(ref|fill|restore)-(all|[0-9]{1,2})',v):
   kind,pick=v.split('-')
   if pick!='all' and int(pick) not in monitor.benchmarks:return self.send_error(400)
   threading.Thread(target=monitor.referee,args=(pick,kind!='ref',kind=='restore'),daemon=True).start()
   self.send_response(303);self.send_header('Location','/?quality='+pick);self.end_headers();return
  if v in ('mend','automend','stopmend'):
   if v=='stopmend':monitor.Path('repairs.enabled').unlink(missing_ok=True)
   else:
    if v=='automend':monitor.Path('repairs.enabled').touch()
    threading.Thread(target=monitor.repairs,args=(v=='automend',),daemon=True).start()
   self.send_response(303);self.send_header('Location','/?gaps=all');self.end_headers();return
  if v=='background':
   monitor.Path('background.enabled').touch()
   self.send_response(303);self.send_header('Location','/?updates=1');self.end_headers();return
  if v=='foreground':
   monitor.Path('background.enabled').unlink(missing_ok=True)
   self.send_response(303);self.send_header('Location','/?updates=1');self.end_headers();return
  if v in ('perfRun','perfToggle'):
   if v=='perfToggle':
    if off83.exists():off83.unlink();wake83.set()
    else:off83.touch()
   else:wake83.set()
   self.send_response(303);self.send_header('Location','/?perf=7');self.end_headers();return
  if v=='quit':
   if monitor.lock.locked() or update.guard.locked():return self.reply(b'Busy. Finish the sync or update before quitting.')
   self.reply(b'Match Atlas stopped. Reopen using Match Atlas.command.')
   threading.Thread(target=server.shutdown).start();return
  if v in ('isync','iauto','ioff'):
   if v=='ioff':monitor.Path('ice.enabled').unlink(missing_ok=True)
   else:
    if v=='iauto':monitor.Path('ice.enabled').touch()
    threading.Thread(target=monitor.ice,daemon=True).start()
   self.send_response(303);self.send_header('Location','/?l=107');self.end_headers();return
  if v in ('fsync','fauto','foff'):
   if v=='foff':monitor.Path('football.enabled').unlink(missing_ok=True)
   else:
    if v=='fauto':monitor.Path('football.enabled').touch()
    threading.Thread(target=monitor.football,daemon=True).start()
   self.send_response(303);self.send_header('Location','/?l=100');self.end_headers();return
  if v in ('d1','dauto','doff'):
   if v=='doff':monitor.Path('d1.enabled').unlink(missing_ok=True)
   else:
    if v=='dauto':monitor.Path('d1.enabled').touch()
    threading.Thread(target=monitor.d1sync,args=(v=='d1',),daemon=True).start()
   self.send_response(303);self.send_header('Location','/?l=105');self.end_headers();return
  if v in ('hoops','bauto','boff'):
   if v=='boff':monitor.Path('basket.enabled').unlink(missing_ok=True)
   else:
    if v=='bauto':monitor.Path('basket.enabled').touch()
    threading.Thread(target=monitor.basketball,daemon=True).start()
   self.send_response(303);self.send_header('Location','/?l=103');self.end_headers();return
  if self.path=='/software':
   if v not in ('manual','instant','check','auto','off','local','backup','rollback'):return self.send_error(400)
   threading.Thread(target=update.task,args=(v,),daemon=True).start()
   self.send_response(303);self.send_header('Location','/?updates=1');self.end_headers();return
  if v=='off':monitor.Path('daily.enabled').unlink(missing_ok=True)
  else:
   if v=='daily':monitor.Path('daily.enabled').touch()
   threading.Thread(target=monitor.run,args=({int(v)} if v.isdigit() else set(range(76)),),daemon=True).start()
  self.send_response(303);self.send_header('Location','/?audit=1');self.end_headers()
 def do_GET(self):
  u=urlsplit(self.path)
  if u.path=='/slate':
   args=parse_qs(u.query)
   return self.reply(json.dumps(slate(args.get('k',[''])[0],args.get('date',[''])[0])).encode(),'application/json')
  if u.path=='/soccer':return self.reply(open('Soccer.html','rb').read())
  if u.path=='/favicon.ico':
   self.send_response(204);self.end_headers();return
  if u.path!='/':
   alias=u.path.lower().rstrip('/')
   mobile=isinstance(self,MobileApp)
   if alias in ('/phone','/tailscale','/index.html','/atlas') or (mobile and ('text/html' in self.headers.get('Accept','') or self.headers.get('Sec-Fetch-Mode')=='navigate')):
    dest='/?phone=1' if not mobile and alias in ('/phone','/tailscale') else '/'
    self.send_response(302);self.send_header('Location',dest);self.end_headers();return
   return self.send_error(404)
  db=sqlite3.connect('file:atlas.sqlite?mode=ro',uri=True)
  try:self.render(db,{k:v[0] for k,v in parse_qs(u.query).items()})
  finally:db.close()
 def render(self,db,q):
  def rows(sql,*args):return db.execute(sql,args).fetchall()
  lid=q.get('l','1');lg=rows('select sport,name from leagues where id=?',lid)
  if not lg:return self.send_error(400)
  sport,name=lg[0]
  def link(label,**opts):return '<a href="?'+e(urlencode(dict(q,**opts)))+'">'+e(label)+'</a>'
  page=shell(q,sport)+pin_script()
  if q.get('learning'):
   with closing(store83()) as c:return self.reply((page+center102(c)).encode())
  if q.get('props101') in {str(k) for k in titles96}:
   with closing(store83()) as c:return self.reply((page+report101(db,c,int(q['props101']),q)).encode())
  if q.get('audit97') in {str(k) for k in titles96}:
   with closing(store83()) as c:return self.reply((page+panel97(c,int(q['audit97']))).encode())
  league=q.get('lab96') or q.get('football91') or q.get('hoops89') or ('107' if q.get('nhl90') else '108' if q.get('mlb92') else '')
  if league in ('100','101','102','104','105','106','107','108'):
   with closing(store83()) as c:return self.reply((page+hub96(db,c,int(league),q)).encode())
  if q.get('wn88'):return self.reply((page+wn88(db)).encode())
  if q.get('court85'):
   live='<p><a href="?nbalab='+str(today83())+'">NBA Lab</a> · Live trial · refreshes every 25 seconds</p><script>addEventListener("load",()=>{const k="open-"+location.search;const list=()=>[...document.querySelectorAll("details[data-athlete]")];try{const names=JSON.parse(sessionStorage.getItem(k)||"[]");list().forEach(el=>el.open=names.includes(el.dataset.athlete))}catch{}setTimeout(()=>{try{sessionStorage.setItem(k,JSON.stringify(list().filter(el=>el.open).map(el=>el.dataset.athlete)))}catch{}location.reload()},25000)})</script>'
   try:
    with closing(store83()) as c:live+=live85(c,q['court85'])
   except Exception:
    live+='<p>Fresh NBA box score unavailable. Court status unknown. Estimates paused.</p>'
    if re.fullmatch('[0-9]{5,14}',q['court85']):live+='<a href="?live=nba&amp;event='+q['court85']+'">Check ESPN game details ↗</a>'
   return self.reply((page+live).encode())
  if q.get('perf'):
   with closing(store83()) as c:return self.reply((page+performance83(c,q)).encode())
  if q.get('phone'):return self.reply((page+phone_page(isinstance(self,MobileApp))).encode())
  if not q:
   with closing(store83()) as per:
    last=per.execute('select message from jobs83 order by stamp desc limit 1').fetchone()
    if last and last[0]!='Checked':page+='<p><a href="/?perf=7">NBA coverage</a> '+e(last[0])+'</p>'
  if not q or ('live' in q and not q.get('event')):return self.reply((page+dashboard(q)).encode())
  if 'find' in q:return self.reply((page+find(db,q['find'])).encode())
  if 'watch' in q:return self.reply((page+watch()).encode())
  def action(v,label):
   return '<form method="post" action="/check" style="display:inline"><input type=hidden name=token value="'+monitor.token+'"><button name=action value="'+str(v)+'">'+label+'</button></form>'
  if bg and q.get('updates'):page+=action('quit','Quit Match Atlas')
  if q.get('live'):return self.reply((page+'<a href="?live=all">← Scoreboard</a>'+livepage(q)).encode())
  if q.get('nbalab'):return self.reply((page+nba_lab(db,q)).encode())
  if q.get('soccer98'):
   with closing(open94()) as c:return self.reply((page+soccerlab98(c,q)).encode())
  if q.get('joined94'):return self.reply((page+panel94(db,q)).encode())
  if q.get('soccer93'):return self.reply((page+soccer93(db,q,action)).encode())
  if q.get('quality'):return self.reply((page+audit_report(db,q,action)).encode())
  if q.get('gaps'):return self.reply((page+gapview(db,q,action)).encode())
  if q.get('updates'):
   on=monitor.Path('background.enabled').exists()
   page+=update.page()+'<details><summary>Run without Terminal</summary><p>'+('Currently detached' if bg else 'Currently attached to Terminal')+' · Changes take effect on next restart. No login item. Bookmark the local address while running. Use Quit Match Atlas before restarting.</p>'+action('foreground' if on else 'background','Disable background mode' if on else 'Enable background mode')
   return self.reply((page+'</details>').encode())
  if not q.get('audit'):page+='<details'+(' open' if monitor.ice_busy or monitor.football_busy or monitor.dguard.locked() or monitor.bstatus.startswith('Importing') else '')+'><summary>Sync and coverage · '+e(sport)+'</summary>'
  if sport in ('Hockey','Baseball') or q.get('audit'):
   auto=monitor.Path('ice.enabled').exists()
   page+='<h2>NHL and MLB</h2>'+action('isync','Sync or resume NHL and MLB')+action('ioff' if auto else 'iauto','Disable automatic sync' if auto else 'Enable automatic sync')+link('Refresh status')+'<p>'+e(monitor.ice_state)+'</p><p>Completed games only. NHL seasons use the starting year. Sync checks fastRhockey archives for 2021–22 through early 2023–24. Bulk reports cover participating players and may omit unused goalies or shifts. Each batch also checks up to 100 individual NHL reports. Automatic sync continues in batches while open, retries interruptions after 10 minutes and checks schedules daily. MLB uses 2021–26 archives. B_ means batting, P_ pitching, IPOUTS counts outs. G1 and G2 mark doubleheaders.</p>'
   page+='<p>The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".</p><p>NHL data from NHL game reports and schedules.</p>'
   if monitor.ice_busy and not q.get('g'):page+='<meta http-equiv="refresh" content="15">'
   checks={(k,y):(dt,issue) for k,y,dt,issue in rows('select * from ice_health')}
   report=[]
   for i,n in [(107,'NHL'),(108,'MLB')]:
    for y in range(2026,2020,-1):
     cnt,latest,pl=rows('select count(*),max(day),sum(exists(select 1 from player_stats where game=+g.id)) from games g where league=? and season=?',i,str(y))[0]
     dt,issue=checks.get((n,y),('Pending',''))
     report.append(['<a href="/?l='+str(i)+'&amp;y='+str(y)+'">'+n+' '+str(y)+'</a>',cnt,e(latest),cnt-(pl or 0),e(dt),e(issue or '—')])
   total=rows('select count(*) from games where league=107')[0][0]
   if total:
    left=rows('select count(*) from ('+monitor.NHL_PENDING+')')[0][0]
    page+=f'<progress style="width:100%" max="{total}" value="{total-left}"></progress><p>NHL reports · {total-left:,} / {total:,} ({100*(total-left)/total:.1f}%) · {left:,} pending</p>'
   page+='<details><summary>NHL and MLB coverage</summary>'+table(['Season','Games','Latest','Missing players','Checked','Warnings'],report)+'</details>'
  if sport=='Football' or q.get('audit'):
   auto=monitor.Path('football.enabled').exists()
   page+='<h2>Football · 2021–26</h2>'+action('fsync','Sync football')+action('foff' if auto else 'fauto','Disable daily football sync' if auto else 'Enable daily football sync')+link('Refresh status')+'<p>'+e(monitor.football_state)+'</p><p>First sync downloads roughly 460 MB. Allow 3 GB free for data and backups. Daily sync checks 2026 while running. FBS vs FCS appears under FBS. FCS 2026 is partial. College lines are recorded play counts, not official box scores. Blank means unavailable or no recorded event.</p>'
   if monitor.football_busy and not q.get('g'):page+='<meta http-equiv="refresh" content="15">'
   checks={(k,y):(dt,issue) for k,y,dt,issue in rows('select * from football_health')}
   report=[]
   for i,n in [(100,'NFL'),(101,'FBS'),(102,'FCS')]:
    for y in range(2026,2020,-1):
     cnt,latest,pl,ev=rows('select count(*),max(day),sum(exists(select 1 from player_stats where game=+g.id)),sum(exists(select 1 from plays where game=g.id)) from games g where league=? and season=?',i,str(y))[0]
     dt,issue=checks.get(('nfl' if i==100 else 'college',y),('Pending',''))
     if i==101:issue=issue.replace('2026 FCS partial','')
     report.append(['<a href="/?l='+str(i)+'&amp;y='+str(y)+'">'+n+' '+str(y)+'</a>',cnt,e(latest),pl or 0,ev or 0,e(dt),e(issue or ('Review gaps' if cnt and (pl!=cnt or ev!=cnt) else '—'))])
   page+='<details '+('open' if q.get('audit') else '')+'><summary>Football coverage and source warnings</summary>'+table(['League','Games','Latest','With players','With plays','Last attempt','Review'],report)+'</details>'
  if sport=='Basketball' or q.get('audit'):
   enabled=monitor.Path('d1.enabled').exists()
   page+='<h2>Division I basketball</h2><a href="?l=105">D1 Men</a><a href="?l=106">D1 Women</a>'+action('d1','Sync D1')+action('doff' if enabled else 'dauto','Disable daily D1 sync' if enabled else 'Enable daily D1 sync')+link('Refresh status')+'<p>'+e(monitor.dstatus)+'</p>'
   if monitor.dguard.locked() and not q.get('g'):page+='<meta http-equiv="refresh" content="15">'
   report=[]
   for i,title in [(105,'Men'),(106,'Women')]:
    for yr in range(2027,2021,-1):
     season=str(yr-1)+'-'+str(yr)[2:]
     num,latest,partial=rows("select count(*),max(day),sum((select count(distinct side) from player_stats where game=+g.id)<2) from games g where league=? and season=?",i,season)[0]
     ch=rows('select checked,issue from hoops where league=? and year=?',i,yr)
     pct=100*(num-partial)/num if num else 0
     color='#076446' if pct>=99.5 else '#926100' if pct>=95 else '#ab2323'
     report.append(['<a href="?l='+str(i)+'&amp;y='+season+'">'+title+' '+season+'</a>',num,e(latest),partial or 0,(f'<b style="color:{color}">{pct:.2f}%</b>' if num else '—'),e(ch[0][0]) if ch else 'Pending',e(ch[0][1] or 'Imported') if ch else 'Not synced'])
   page+='<details><summary>D1 coverage and missing player stats</summary>'+table(['Season','Games','Latest','Incomplete games','Coverage','Checked','Review'],report)+'</details><p>SportsDataverse · ESPN. Both teams must appear in that season’s standings. About 1.2 GB for the initial download. Player totals flags count team lines withheld when fewer than five players qualify or points disagree. Enable automatic repairs in Data gaps for individual retries. Review shows the last archive check. Completed games only.</p>'
  if lid in ('103','104') or q.get('audit'):
   auto=monitor.Path('basket.enabled').exists()
   page+='<h2>NBA & WNBA</h2>'+action('hoops','Sync basketball')+action('boff' if auto else 'bauto','Disable daily basketball sync' if auto else 'Enable daily basketball sync')+'<a href="?l='+lid+'">Refresh status</a><p>'+e(monitor.bstatus)+'</p>'
   if monitor.bstatus.startswith('Importing') and not q.get('g'):page+='<meta http-equiv="refresh" content="12">'
   report=[]
   for i,(code,last) in monitor.basket.items():
    for yr in range(last,last-6,-1):
     season=str(yr) if i==104 else str(yr-1)+'-'+str(yr)[2:]
     num,latest=rows('select count(*),max(day) from games where league=? and season=?',i,season)[0]
     ch=rows('select checked,issue from hoops where league=? and year=?',i,yr)
     report.append(['<a href="?l='+str(i)+'&amp;y='+season+'">'+code.upper()+' '+season+'</a>',num,e(latest),e(ch[0][0]) if ch else 'Pending',e(ch[0][1] or 'Imported') if ch else 'Not synced'])
   page+='<details '+('open' if q.get('audit') else '')+'><summary>Basketball coverage · 12 seasons</summary>'+table(['Season','Games','Latest','Checked','Status'],report)+'</details><p>SportsDataverse · ESPN seasonal box scores. First sync downloads both leagues. Daily sync updates the latest season of each while open. Failed player totals are withheld. No live play-by-play.</p>'
  if q.get('audit'):
   totals=rows('''select l.sport,l.name,count(g.id),max(g.day),sum(exists(select 1 from player_stats where game=+g.id)),sum((select count(*) from team_stats where game=+g.id and stats!='{}')=2),sum(coalesce(length(g.home)+length(g.away)+length(g.source)+32,0)) from leagues l left join games g on g.league=l.id group by l.id order by l.sport,l.name''')
   storage=dict(rows('''select sport,sum(bytes) from (select league,sum(length(cast(stats as blob))+length(name)) bytes from player_stats p join games g on p.game=g.id group by league union all select league,sum(length(stats)) from team_stats p join games g on p.game=g.id group by league union all select league,sum(length(data)) from plays p join games g on p.game=g.id group by league) a join leagues l on l.id=a.league group by sport'''))
   page+='<h2>Database health</h2><p>SQLite · %.1f MiB · estimated statistics and play storage by sport</p>'%(os.path.getsize('atlas.sqlite')/1048576)+table(['Sport','Stats & plays (MiB)'],[[e(t),round(storage.get(t,0)/1048576,2)]for t in sorted(set(r[0] for r in totals))])
   page+='<details><summary>All leagues · share of stored games with records</summary><p>Presence of data does not guarantee complete schedules or full rosters.</p>'+table(['Sport','League','Games','Latest','Both team records','Any players'],[[e(t),e(n),cnt,e(dt),str(round(100*ts/cnt,1))+'%' if cnt else '—',str(round(100*ps/cnt,1))+'%' if cnt else '—']for t,n,cnt,dt,ps,ts,_ in totals])+'</details>'
   enabled=monitor.Path('daily.enabled').exists()
   page+='<h2>Coverage by season</h2>'+action('all','Check and repair 58 feeds')+action('off' if enabled else 'daily','Disable daily checks' if enabled else 'Enable daily checks')+'<a href="/?audit=1">Reload status</a><p>Daily checks run while the app is open. Repairs fill missing data from matching fixtures. Conflicting scores and dates require review. Counts flag possible gaps, including matches with fewer than 11 player records on either side. An archived competition has no automatic source check.</p>'
   if monitor.lock.locked():page+='<meta http-equiv="refresh" content="8">'
   checks={i:(dt,latest,fixed,issue) for i,dt,latest,fixed,issue in rows('select * from checks')}
   summary=rows('''with team as (select game,count(*) n from team_stats where stats!='{}' group by game),
   players as (select game,sum(side='H') h,sum(side='A') a from player_stats group by game)
   select league,season,count(*),max(day),sum(day is null),sum(coalesce(team.n,0)<2),sum(coalesce(players.h,0)<11 or coalesce(players.a,0)<11) from games left join team on team.game=games.id left join players on players.game=games.id where league<76 group by league,season order by season desc''')
   items=[];warnings=0
   for i,n in rows('select id,name from leagues where id<76 order by name'):
    seasons=[r for r in summary if r[0]==i][:6]
    if n in monitor.sources and i not in (5,6,9,13,16,21,25,37,38,39,45):
     years=[str(k) if monitor.sources[n][1]=='2026' else str(k)+'-'+str(k+1)[-2:] for k in range(2021,2027)]
     missing=[y for y in years if y not in {r[1] for r in seasons}]
     if missing:
      warnings+=1
      items.append([e(n),'Missing years',0,'—',e(', '.join(missing)),'Historical import needed'])
    for j,(_,y,count,end,undated,t,p) in enumerate(seasons):
     dt,latest,fixed,issue=checks.get(i,('Never',None,0,''))
     notes=[]
     if t:notes.append(str(t)+' team gaps')
     if p:notes.append(str(p)+' roster gaps')
     if undated:notes.append(str(undated)+' undated')
     mapped=n in monitor.sources and monitor.sources[n][1]==y
     if mapped and issue:notes.append(issue)
     warnings+=bool(notes)
     items.append(['<a href="/?l='+str(i)+'&amp;y='+e(y)+'">'+e(n)+'</a>',e(y),count,e(end),e(' · '.join(notes) or 'Basic checks passed'),e(dt+' · '+str(fixed)+' fixes')+action(i,'Retry') if mapped else 'Archive'])
   page+='<h3>'+str(warnings)+' season rows with possible gaps</h3><p>Latest six available seasons per competition. Missing-year checks cover selected annual leagues only. A basic pass checks dates and record counts only. Unplayed or postponed games cannot be identified from results alone.</p>'+table(['Competition','Season','Games','Last score','Review','Local check'],items)
   return self.reply(page.encode())
  page+='</details>'
  leagues=rows('select l.id,l.name,count(g.id) from leagues l left join games g on g.league=l.id where sport=? group by l.id order by l.name',sport)
  page+='<form>'+sel('l',[(i,n+' · '+(str(c) if c else 'Pending')) for i,n,c in leagues],lid)+'</form>'
  seasons=[x[0] for x in rows('select distinct season from games where league=? order by season desc',lid)]
  if not seasons:return self.reply((page+'<h2>'+e(name)+'</h2><p>No games imported yet.</p>').encode())
  y=q.get('y','recent');team=q.get('team','');player=q.get('player','')
  page+='<form><input type=hidden name=l value="'+e(lid)+'">'+sel('y',[('recent','Latest 6 available seasons'),('all','All archived seasons')]+[(x,x) for x in seasons],y)+'<input name=team placeholder="Team or abbreviation" value="'+e(team)+'">'
  if sport in ('Soccer','Basketball','Football','Hockey','Baseball'):page+='<input name=player placeholder="Player name" value="'+e(player)+'">'
  page+='<button>Search</button> <a href="?l='+e(lid)+'">Reset</a></form>'
  where=' from games g where league=?';args=[lid]
  if y!='all':
   ys=seasons[:6] if y=='recent' else [y];where+=' and season in ('+','.join('?'*len(ys))+')';args+=ys
  if team:where+=' and (home like ? or away like ?)';args+=['%'+team+'%']*2
  if player:where+=' and exists(select 1 from player_stats p where p.game=g.id and p.name like ?)';args+=['%'+player+'%']
  sql='select id,day,season,home,h,a,away,source'+where+' order by day desc,id desc'
  if q.get('csv'):
   buf=io.StringIO();w=csv.writer(buf);w.writerow('id date season home home_score away_score away source'.split());w.writerows(rows(sql,*args));return self.reply(buf.getvalue().encode('utf-8-sig'),'text/csv')
  count,start,end=rows('select count(*),min(day),max(day)'+where,*args)[0]
  if sport=='Soccer':
   gaps=rows('select count(*) from (select id'+where+''') a where (select count(*) from team_stats where game=a.id and stats!='{}')<2 or (select count(*) from player_stats where game=a.id and side='H')<11 or (select count(*) from player_stats where game=a.id and side='A')<11''',*args)[0][0]
   if gaps:page+='<p style="color:#944515">Review · '+str(gaps)+' games in this selection have partial or missing team or player records.</p>'
   if name in monitor.sources:page+=action(lid,'Check current feed · '+monitor.sources[name][1])
  page+='<h2>'+star('league:'+lid,name,saved())+e(name)+' · '+format(count,',')+' games</h2><p>'+e(start)+' — '+e(end)+' · Coverage may have gaps. '+link('Export CSV',csv=1)+'</p>'
  game=q.get('g');match=rows('select day,home,h,a,away from games where league=? and id=?',lid,game)
  if match:
   if sport=='Soccer':page+='<p><a href="?joined94='+lid+'&amp;id94=Atlas:'+str(int(game))+'">Combined match report</a></p>'
   day,h,x,y,a=match[0];page+=link('Back to results',g='')+'<h2>'+e(h)+' '+str(x)+' – '+str(y)+' '+e(a)+'</h2>'+e(day)
   stats={s:json.loads(v) for s,v in rows('select side,stats from team_stats where game=?',game)}
   added=rows('select side,fields from reference_stats where game=?',game)
   if added:page+='<p>Football-Data.co.uk · '+e(' / '.join(s+' · '+', '.join(json.loads(fields)) for s,fields in added))+'</p>'
   if not stats:page+='<p>Score only. No detailed stats available.</p>'
   else:page+=table([h,'Metric',a],[[e(stats.get('H',{}).get(k)),e(k),e(stats.get('A',{}).get(k))] for k in dict.fromkeys(k for z in stats.values() for k in z)])
   if sport=='Football':
    events=rows('select data from plays where game=?',game)
    if events:page+='<details><summary>Recorded plays</summary>'+table(['Q','Clock','Offense','Down','To go','Yards to goal','Event'],[[e(x) for x in line] for line in json.loads(monitor.gzip.decompress(events[0][0]))])+'</details>'
    page+='<p>NFL · nflverse. Depth values with dates reflect that snapshot, not game-day roles. College · cfbfastR and SportsDataverse. RZ counts recorded events inside the 20. College statistics are approximate. Missing categories are not zeros.</p>'
   for side,t in [('H',h),('A',a)]:
    ps=rows('select name,stats from player_stats where game=? and side=?',game,side)
    keys='Position Starter Minutes Goals Assists Shots SOT Yellow Red Saves'.split()
    if sport in ('Basketball','Football','Hockey','Baseball'):keys=[]
    keys=list(dict.fromkeys(keys+[k for _,z in ps for k in json.loads(z)]))
    if sport=='Basketball' and not ps:page+='<p>'+e(t)+' · Player box score missing or failed validation.</p>'
    if ps:page+='<h3>'+e(t)+'</h3>'+table(['Player']+keys,[[link(n,player=n,g='',team='',p=0)]+[e(json.loads(z).get(k)) for k in keys] for n,z in ps])
  else:
   off=max(0,min(count,int(q.get('p','0')[:7]) if q.get('p','0')[:7].isdecimal() else 0))
   if player and sport in ('Basketball','Football','Hockey','Baseball'):
    log=rows('select g.day,g.home,g.away,z.side,z.name,z.stats from games g join player_stats z on z.game=g.id '+where.split(' games g ')[1]+' and z.name like ? order by g.day desc limit 20',*args,'%'+player+'%')
    metrics=['Min','PTS','REB','AST','3PM','STL','BLK','TO']
    if sport=='Hockey':metrics='toi goals assists points sog hits blockedShots saves goalsAgainst'.split()
    if sport=='Baseball':metrics='B_AB B_R B_H B_HR B_RBI B_SB P_IPOUTS P_ER P_K'.split()
    if sport=='Football':metrics='Cmp Att PassY PassTD Carries RushY Targets Rec RecY Solo Sacks'.split()
    page+='<h3>Latest 20 matching player lines</h3>'+table(['Date','Player','Team','Opponent']+metrics,[[e(d),e(n),e(h if side=='H' else a),e(a if side=='H' else h)]+[e(json.loads(z).get(k)) for k in metrics] for d,h,a,side,n,z in log])
   page+=table(['Date','Season','Home','Score','Away','Source'],[[e(d),e(y),e(h),link(str(x)+' – '+str(v),g=i),e(a),e(s)] for i,d,y,h,x,v,a,s in rows(sql+' limit 30 offset ?',*args,off)])
   if off:page+=link('Previous',p=max(0,off-30))
   if off+30<count:page+=link('Next',p=off+30)
  self.reply((page+'<p>V7 stores repairs in SQLite. V4 tools remain separate. Sources and credits in README.txt.</p>').encode())
import shutil,atexit
phone_lock=threading.RLock()
phone_flag=monitor.Path('phone.enabled')
phone={'process':None,'gateway':None,'url':'','message':'Off','lines':[]}
def phone_stop():
 with phone_lock:
  proc=phone['process'];gw=phone['gateway']
  phone.update(process=None,gateway=None,url='',message='Off',lines=[])
  if gw:gw.shutdown();gw.server_close()
  if proc and proc.poll() is None:
   proc.terminate()
   try:proc.wait(3)
   except subprocess.TimeoutExpired:proc.kill()
atexit.register(phone_stop)
class MobileApp(App):
 def permitted(self):
  identities=self.headers.get_all('Tailscale-User-Login',[])
  if identities!=[self.server.owner] or self.server is not phone['gateway']:return False
  if self.headers.get('Host') not in (self.server.public,'127.0.0.1:'+str(self.server.server_port)):return False
  if self.command=='POST' and self.headers.get('Origin')!='https://'+self.server.public:return False
  return True
 def end_headers(self):
  self.send_header('Cache-Control','no-store')
  self.send_header('Referrer-Policy','no-referrer')
  self.send_header('X-Frame-Options','DENY')
  super().end_headers()
 def do_GET(self):
  if not self.permitted():return self.send_error(403)
  super().do_GET()
 def do_POST(self):
  if not self.permitted() or self.path=='/phone':return self.send_error(403)
  self.headers.replace_header('Host','127.0.0.1:'+str(self.server.server_port))
  super().do_POST()
def phone_start():
 with phone_lock:
  phone_stop()
  try:
   cli=next((x for x in ['/Applications/Tailscale.app/Contents/MacOS/Tailscale','/opt/homebrew/bin/tailscale','/usr/local/bin/tailscale',shutil.which('tailscale')] if x and os.access(x,os.X_OK)),None)
   if not cli:raise ValueError('Install Tailscale on this Mac, connect it and try again.')
   env=dict(os.environ,TAILSCALE_BE_CLI='1')
   def query(*args):
    r=subprocess.run([cli,*args],env=env,capture_output=True,timeout=8,text=True)
    if r.returncode:raise ValueError(r.stderr[:350] or 'Connect Tailscale on this Mac.')
    return json.loads(r.stdout or '{}') or {}
   info=query('status','--json')
   if info.get('BackendState')!='Running':raise ValueError('Connect Tailscale on this Mac first.')
   device=info['Self'];owner=info['User'][str(device['UserID'])]['LoginName']
   dns=device['DNSName'].rstrip('.')
   if not owner or not re.fullmatch('[a-zA-Z0-9.-]+[.]ts[.]net',dns):raise ValueError('Check the Mac account and enable MagicDNS.')
   config=query('serve','status','--json')
   port=next((p for p in (8443,8444,9443) if str(p) not in json.dumps(config)),None)
   if not port:raise ValueError('The private web ports are already in use.')
   gw=ThreadingHTTPServer(('127.0.0.1',0),MobileApp);gw.owner=owner;gw.public=dns+':'+str(port)
   phone.update(gateway=gw,url='https://'+gw.public+'/',message='Starting private access…')
   threading.Thread(target=gw.serve_forever,daemon=True).start()
   proc=subprocess.Popen([cli,'serve','--https='+str(port),'http://127.0.0.1:'+str(gw.server_port)],env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
   phone['process']=proc
   def follow():
    for line in proc.stdout:
     if proc is not phone['process']:return
     phone['lines']=(phone['lines']+[line.strip()[:600]])[-12:]
     if gw.public in line or 'Available within' in line or 'Press Ctrl+C' in line:phone['message']='Private access · '+owner
    if proc is phone['process']:phone['message']='Stopped. Review the Tailscale message below and retry.';phone['url']=''
   threading.Thread(target=follow,daemon=True).start()
  except Exception as exc:
   phone_stop();phone['message']='Setup incomplete · '+str(exc)
def phone_page(mobile):
 out='<h1>Phone access</h1>'
 if mobile:return out+'<p>Connected privately to Match Atlas. Manage sharing on your Mac.</p><a href="/">Open Atlas</a>'
 out+='<article><h3>'+e(phone['message'])+'</h3><p>Install <a href="https://tailscale.com/download" target="_blank" rel="noreferrer">Tailscale</a> on your Mac and phone. Connect both with the same personal login. Keep Atlas running and the Mac awake. Only devices using this login can open Atlas.</p>'
 if phone['url'] and phone['message'].startswith('Private access'):
  out+='<p>Send this full address to your phone. Open it in Safari or Chrome while Tailscale is connected. Keep the port number and final slash.</p><input aria-label="Private Atlas address" readonly id="mobileURL" style="width:100%" value="'+e(phone['url'])+'"><button id="copyMobile">Copy phone link</button><span id="copyStatus" role="status"></span>'
  out+="""<script>document.querySelector('#copyMobile').onclick=async function(){
   const field=document.querySelector('#mobileURL');field.select();
   try{await navigator.clipboard.writeText(field.value);document.querySelector('#copyStatus').textContent=' Link copied'}
   catch(err){document.querySelector('#copyStatus').textContent=' Press Command+C to copy'}
  }</script>"""
  out+='<p>If an old bookmark gives an error, replace it with this address. <a href="'+e(phone['url'])+'" target="_blank" rel="noreferrer">Test private link</a></p>' 
 out+='<form method="post" action="/phone"><input type="hidden" name="token" value="'+monitor.token+'"><button name="mode" value="on">'+('Retry' if phone_flag.exists() else 'Enable phone access')+'</button><button name="mode" value="off">Disable</button></form><a href="/?phone=1">Refresh status</a>'
 if phone['lines']:
  txt='\n'.join(phone['lines'])
  out+='<pre style="white-space:pre-wrap;overflow-wrap:anywhere">'+e(txt)+'</pre>'
  match=re.search(r'https://login[.]tailscale[.]com/[a-zA-Z0-9_?=./&%-]+',txt)
  if match:out+='<a href="'+e(match[0])+'" target="_blank" rel="noreferrer">Review Tailscale setup</a>'
 if phone['message'].startswith('Starting'):out+='<meta http-equiv="refresh" content="5">'
 return out+'<p>Approve HTTPS in Tailscale if prompted, then retry. Access starts again with Atlas until disabled. No router changes are needed.</p></article>'

supervisor="""
import os,sys,subprocess,time,shutil
from pathlib import Path
ready=Path('restart.ready')
ready.unlink(missing_ok=True)
if Path('previous').exists():shutil.rmtree('previous')
Path('app').rename('previous')
try:
 Path('pending').rename('app')
 p=subprocess.Popen([sys.executable,'app/atlas.py'])
 for _ in range(600):
  if ready.exists():
   ready.unlink(missing_ok=True)
   sys.exit(p.wait())
  if p.poll() is not None:break
  time.sleep(.1)
 if p.poll() is None:
  p.kill();p.wait()
except Exception as e:print(e,flush=True)
if Path('app').exists():Path('app').rename('failed-'+str(time.time_ns()))
Path('previous').rename('app')
Path('auto.enabled').unlink(missing_ok=True)
with open('history.txt','a') as f:print('Startup failed. Previous software restored. Daily checks paused.',file=f)
os.execv(sys.executable,[sys.executable,'app/atlas.py'])
"""
def restart():
 time.sleep(1)
 phone_stop()
 server.shutdown()
 server.server_close()
 os.environ['ATLAS_RESTART_PORT']=str(server.server_port)
 os.execv(sys.executable,[sys.executable,'-c',supervisor])
if __name__=='__main__':
 port=int(os.environ.pop('ATLAS_RESTART_PORT','0'))
 if not port and not bg and monitor.Path('background.enabled').exists():
  with open('background.log','a') as dest:
   subprocess.Popen([sys.executable,'-c','import time,sys,os;time.sleep(2);os.execv(sys.executable,[sys.executable,"launch.py"])'],env=dict(os.environ,ATLAS_BACKGROUND='1'),start_new_session=True,stdin=subprocess.DEVNULL,stdout=dest,stderr=dest)
  print('Opening Match Atlas in background. Use Quit Match Atlas in your browser to stop.');sys.exit(0)
 server=ThreadingHTTPServer(('127.0.0.1',port),App)
 update.restart=restart
 threading.Thread(target=loop83,daemon=True).start()
 threading.Thread(target=loop89,daemon=True).start()
 threading.Thread(target=loop91,daemon=True).start()
 threading.Thread(target=loop92,daemon=True).start()
 threading.Thread(target=loop96,daemon=True).start()
 threading.Thread(target=loop97,daemon=True).start()
 threading.Thread(target=run93,daemon=True).start()
 threading.Thread(target=fill98,daemon=True).start()
 threading.Thread(target=run94,daemon=True).start()
 if phone_flag.exists():threading.Thread(target=phone_start,daemon=True).start()
 threading.Thread(target=monitor.repair_daily,daemon=True).start()
 threading.Thread(target=monitor.d1daily,daemon=True).start()
 threading.Thread(target=monitor.idaily,daemon=True).start()
 threading.Thread(target=monitor.fdaily,daemon=True).start()
 threading.Thread(target=update.daily,daemon=True).start()
 threading.Thread(target=monitor.bdaily,daemon=True).start()
 threading.Thread(target=monitor.schedule,daemon=True).start()
 url='http://127.0.0.1:'+str(server.server_port)
 monitor.Path('local-address.txt').write_text(url);print(url,flush=True); 
 if port:monitor.Path('restart.ready').touch()
 else:webbrowser.open(url)
 server.serve_forever()
 if update.guard.locked():threading.Event().wait()
