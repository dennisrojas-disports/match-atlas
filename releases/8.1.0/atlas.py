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
</style>"""
import re
from contextlib import closing
def shell(q,sport):
 nav='<aside><a class="brand" href="/"><svg viewBox="0 0 36 36"><path fill="#64e9be" d="M0 31 14 5h8L8 31zm13 0 11-21 12 21h-9l-3-7-4 7z"/></svg>Match Atlas</a><button id="menu" aria-expanded="false" onclick="this.setAttribute(&quot;aria-expanded&quot;,this.parentNode.classList.toggle(&quot;expanded&quot;))">Menu</button>' 
 for label,items in [('Dashboard',[('◎','NBA Lab','nbalab='+str(datetime.date.today())),('◫','Performance','perf=7'),('◉','Scores','live=all'),('☆','Watchlist','watch=1'),('▯','Phone access','phone=1')]),('Archive',[('◍','Soccer','l=1'),('◈','Football','l=100'),('◉','Basketball','l=103'),('◌','Baseball','l=108'),('◇','Hockey','l=107')]),('Manage',[('▦','Coverage audit','quality=all'),('▤','Data gaps','gaps=all'),('↻','Coverage & repairs','audit=1'),('↑','Update center','updates=1')])]:
  nav+='<strong>'+label+'</strong>'
  for icon,n,param in items:
   key=param.split('=')[0]
   active=(not q and key=='live') or (key in q and (key!='l' or n==sport))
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
 if time.time()-injcache.get('at',0)<120:return injcache['value']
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

def prop79(g,report,opp=None,home=False):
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
  if opp is not None:adjust80(markets,round(m,1),rows,opp,home)
  markets+=extra83(rows,m)
  out.append([name,report.get(name,''),round(m,1),len(rows),markets])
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
def player82(snap):
 stamp,teams=snap
 out='<details class="roster"><summary>Player projections</summary><p>Tap a player for thresholds, defensive stats and milestones. Estimates assume the player takes the court.</p>'
 for team,(players,m),listed in teams:
  out+='<h3>'+e(team)+'</h3>'
  if not listed:out+='<p>Availability unconfirmed</p>'
  if m<239:out+='<p>Incomplete rotation</p>'
  for name,status,mins,count,markets in players:
   out+='<details class="player" data-name="'+e(name)+'"><summary><b>'+e(name)+'<small>'+str(mins)+' min · '+e(status or str(count)+' games')+'</small></b>'
   for k,label in [(0,'PTS'),(2,'REB'),(3,'AST'),(6,'PRA')]:out+=f'<span><small>{label}</small>{markets[k][0]}</span>'
   out+='</summary><p>'+str(count)+' appearances'+(' · Small sample' if count<10 else '')+'</p>'
   for j,(title,(value,rates)) in enumerate(zip(['Points','Threes made','Rebounds','Assists','Blocks','Steals','PRA','Double-double','Triple-double','Points + rebounds','Points + assists','Rebounds + assists','Steals + blocks','Turnovers'],markets)):
    out+='<strong>'+title+(f' · {value}' if j not in (7,8) else '')+'</strong><div class="rates">'
    if count>=5:
     for rate in rates:
      line,pct=rate.split()
      out+='<span>'+(line if j not in (7,8) else 'Chance')+'<b>'+pct+'</b></span>'
    else:out+='Fewer than five games'
    out+='</div>'
   out+='</details>'
 out+='<details><summary>Projection sources and method</summary><p>'+e(stamp)+'</p><p>Minutes use the last 10 team games. Rates use up to 35 appearances. '
 out+=('Adjusted estimates include recent form, opponent allowances and home court. Some targets, including triple-doubles, retain historical rates.' if stamp.startswith('Model 2') else 'Original pregame estimates use weighted historical frequencies.')
 return out+' Added combinations and turnovers use historical frequencies and projected minutes. A displayed 0% or 100% is no guarantee.</p></details></details>'
def deck82(store,saved,events):
 tables={r[0] for r in store.execute("select name from sqlite_master where type='table'")}
 cards=[];won=done=0
 codes=dict(zip('Hawks Celtics Nets Hornets Bulls Cavaliers Mavericks Nuggets Pistons Warriors Rockets Pacers Clippers Lakers Grizzlies Heat Bucks Timberwolves Pelicans Knicks Thunder Magic 76ers Suns Blazers Kings Spurs Raptors Jazz Wizards'.split(),'ATL BOS BKN CHA CHI CLE DAL DEN DET GSW HOU IND LAC LAL MEM MIA MIL MIN NOP NYK OKC ORL PHI PHX POR SAC SAS TOR UTA WAS'.split()))
 for uid,start,h,o,orig,x,y in saved:
  rec=store.execute('select prob,detail,created from shadow2 where uid=?',(uid,)).fetchone() if 'shadow2' in tables else None
  adv=store.execute('select prob,created,both,baseline,reports from nba_forecast21 where uid=? order by created desc limit 1',(uid,)).fetchone() if 'nba_forecast21' in tables else None
  p=adv[0] if adv else rec[0] if rec else orig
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
  favorite=code(h) if p>.5 else code(o) if p<.5 else 'Even'
  card+=f'<div class="rail" aria-label="{e(favorite)} · {max(p,1-p):.1%}"><div style="width:{max(p,1-p):.2%}"></div></div><div class="spread note"><span>{note}</span><a class="box" href="?live=nba&amp;event={uid}">Game details ↗</a></div>'
  card+=detail83(store,uid,h,o)
  if snap:card+=player82(snap)
  else:card+='<p>No pregame player snapshot saved.</p>'
  card+='<details><summary>How the forecast was made</summary>'
  if adv:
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
  if len(compare)==1:
   cards.append(card+'</details></article>');continue
  card+='</details><details><summary>Compare models</summary>'+table(['Model',e(code(o)),e(code(h))],compare)
  if rec:
   extra=store.execute('select detail from roster2 where uid=? order by created desc limit 1',(uid,)).fetchone() if 'roster2' in tables else None
   card+='<details><summary>Team model score estimate and analysis</summary>'+(extra[0] if extra else rec[1])+'</details>'
  cards.append(card+'</details></article>')
 if not cards:return '<p>No saved forecasts. Open NBA Lab before tipoff with a current archive.</p>'
 return f'<div class="spread"><h2>{len(cards)} saved matchups</h2><span class="chip">'+(f'{won} correct in {done} finals' if done else 'Pregame win chances')+'</span></div><div class="deck">'+''.join(cards)+'</div><p id="noGames" hidden>No matching games.</p>'

propfirst79=json.loads(zlib.decompress(base64.b64decode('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')))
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
  return day==str(today83()) and ev and not err and ev['date']==start and nba_pair(ev)==(h,o) and ev['status']['type']['state']=='pre' and now()<datetime.datetime.fromisoformat(start.replace('Z','+00:00')) and min(len(games[h]),len(games[o]))>=5
 if any(ready(*r[:4]) for r in saved):
  out+='<small>Pregame checks every three minutes while visible</small>'
  try:data,stamp=v2injuries()
  except Exception:out+='<p>Injury feed unavailable or stale. Check the last saved timestamp.</p>'
 ready.model=v21
 lines=current83(day) if any(ready(*r[:4]) for r in saved) else {}
 feed,feedstamp=data,stamp
 alerts=out;out=info+prop_report80()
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
     data=hybrid83(prev['reports'],pair,games,h,o)
    else:data=hybrid83(feed,pair,games,h,o)
    if any(z.get('confirmed') for z in pair):stamp=now().isoformat(timespec='seconds')
   record83(store,uid,start,h,o,day,p,games,lines,feed,feedstamp,ready)
   newest=store.execute('select stamp from card83 where uid=? order by stamp desc limit 1',(uid,)).fetchone()
   if previous and newest and previous[1]==newest[0] and store.execute('select 1 from props80 where uid=?',(uid,)).fetchone() and store.execute('select 1 from shadow2 where uid=?',(uid,)).fetchone():continue
   if not isinstance(v21,str):save78(store,uid,start,h,o,day,p,data,stamp,live21,ready)
   detail=v2detail(h,o,games,result,data,stamp,uid)
   with store:
    if ready(uid,start,h,o):
     store.execute('insert or ignore into shadow2 values(?,?,?,?,?)',(uid,day,now().isoformat(),p,detail))
     if data and store.execute('select prob from shadow2 where uid=?',(uid,)).fetchone()[0]==p:
      store.execute('insert or ignore into roster2 values(?,?,?,?)',(uid,stamp,now().isoformat(),detail))
  if ready(uid,start,h,o) and day==str(today83()) and (data or not store.execute("select 1 from props80 where uid=?",(uid,)).fetchone()):
   allowed={t:([mean(v) for v in zip(*(r[8] for r in games[t][-15:]))] or [112,13,44,25,5,8,181,1,.1]) for t in (o,h)}
   payload=['Model 2 · '+now().isoformat(timespec='seconds')+' · Availability '+stamp,[[t,prop79(games[t],data.get(t,{}),allowed[o if t==h else h],t==h),t in data] for t in (o,h)]]
   with store:
    if ready(uid,start,h,o):store.execute('insert or ignore into props80 values(?,?,?)',(uid,stamp,json.dumps(payload)))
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
    const keys=new Set([...old.querySelectorAll('details[open]')].map(key));
    game.querySelectorAll('details').forEach(d=>d.open=keys.has(key(d)));
   });
   cur.replaceWith(next);filter();
  }catch(err){}
 },180000);
});
</script>"""

from zoneinfo import ZoneInfo
from pathlib import Path
import urllib.request
east83=ZoneInfo('America/New_York')
def today83():return datetime.datetime.now(east83).date()
def utc83():return datetime.datetime.now(datetime.timezone.utc)
def parse83(t):return datetime.datetime.fromisoformat(t.replace('Z','+00:00'))
def store83():
 c=sqlite3.connect('nba-tests.sqlite',timeout=20)
 c.executescript("""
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
   teams.append(dict(confirmed=confirmed,starters=[p['playerName'] for p in active],inactive=[p['playerName'] for p in players if p.get('lineupStatus')=='Confirmed' and p.get('rosterStatus')=='Inactive'],roster=[p['playerName'] for p in players if p.get('lineupStatus')=='Confirmed']))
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
def record83(c,uid,start,h,o,day,p,games,lines,data,stamp,ready):
 if not ready(uid,start,h,o):return
 when=utc83()
 if when.astimezone(east83).date().isoformat()!=day:return
 pair=lines.get((abbr83.get(h.split()[-1]),abbr83.get(o.split()[-1])),[{},{}])
 prev=c.execute('select info from card83 where uid=? order by stamp desc limit 1',(uid,)).fetchone()
 if prev:
  old=json.loads(prev[0])
  for j,z in enumerate(pair):
   if old['lines'][j].get('confirmed') and not z.get('confirmed'):pair[j]=old['lines'][j]
  if old['both'] and not (h in data and o in data):data=old['reports'];stamp=old['feed']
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
 # Evaluate a calibration candidate separately, using only earlier settled dates.
 prior=list(c.execute("""select f.raw,p.hs>p.vs from card83 f join picks p on f.uid=p.uid where p.hs is not null and f.day<? and f.stamp=(select max(stamp) from card83 where uid=f.uid)""",(day,)))
 bucket=[(max(v,1-v),(v>=.5)==bool(y)) for v,y in prior if int(max(v,1-v)*10)==int(max(raw,1-raw)*10)]
 alt=raw
 if len(bucket)>=30:
  adj=sum(y-v for v,y in bucket)/(len(bucket)+100)
  alt=min(.99,max(.01,raw+adj*(1 if raw>=.5 else -1)))
 info=dict(lines=pair,both=both,feed=stamp,reports=reports,sim=simulate83(uid,games,h,o,raw),count=len(bucket),model='team' if isinstance(ready.model,str) else 'rotation')
 last=c.execute('select stamp,info,raw from card83 where uid=? order by stamp desc limit 1',(uid,)).fetchone()
 if last and json.loads(last[1]).get('court') and json.loads(last[1])['lines']==pair and json.loads(last[1])['reports']==reports and last[2]==raw and (when-parse83(last[0])).total_seconds()<3600:return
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
   try:t=parse83(snap[0].replace('Model 2 · ','').split(' · ')[0])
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
 if lines_cache83.get('day')!=day or time.time()-lines_cache83.get('at',0)>150:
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
   lost=sum(not start or parse83(start)<utc83() for start, in c.execute("select start from slate83 where day>=? and uid not in (select uid from picks)",(str(day-datetime.timedelta(days=1)),)))
   if lost:warnings.append(str(lost)+' recent games without a pregame forecast')
   with c:c.execute('insert or replace into jobs83 values(?,?,?)',(str(day),utc83().isoformat(),' · '.join(warnings[:5]) or 'Checked'))
 finally:job83.release()
def loop83():
 while True:
  try:
   if (wake83.is_set() or not off83.exists()) and not monitor.pause.is_set():
    wake83.clear();cycle83()
  except Exception as ex:
   with open('nba-performance.log','a') as f:f.write(str(utc83())+' '+str(ex)[:200]+'\n')
  wake83.wait(180 if 11<=utc83().astimezone(east83).hour<=23 else 900)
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
 out=labstyle+'<div id="lab" style="margin:0;padding:0"><small class="now">Basketball &nbsp; / &nbsp; NBA Lab</small><h1>'+date.strftime('%A, %b %d')+'</h1>'
 out+='<div class="spread"><form style="margin:0"><a aria-label="Previous day" href="?nbalab='+str(date-datetime.timedelta(days=1))+'">‹</a><input aria-label="Game date" type=date name=nbalab value="'+day+'" onchange="this.form.submit()"><a aria-label="Next day" href="?nbalab='+str(date+datetime.timedelta(days=1))+'">›</a><a href="?nbalab='+str(datetime.date.today())+'">Today</a></form><a href="?l=103">NBA archive ↗</a><a href="?perf=7">Performance ↗</a></div>'
 out+='<p>Each game shows the latest pregame win chances saved on this device. Forecasts lock at tipoff.</p>'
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
  if q.get('quality'):return self.reply((page+audit_report(db,q,action)).encode())
  if q.get('gaps'):return self.reply((page+gapview(db,q,action)).encode())
  if q.get('updates'):
   on=monitor.Path('background.enabled').exists()
   page+='<h2>Run without Terminal</h2><p>'+('Currently detached' if bg else 'Currently attached to Terminal')+' · Changes take effect on next restart. No login item. Bookmark the local address while running. Use Quit Match Atlas before restarting.</p>'+action('foreground' if on else 'background','Disable background mode' if on else 'Enable background mode')
   return self.reply((page+update.page()).encode())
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
     cnt,latest,pl=rows('select count(*),max(day),sum(exists(select 1 from player_stats where game=g.id)) from games g where league=? and season=?',i,str(y))[0]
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
     cnt,latest,pl,ev=rows('select count(*),max(day),sum(exists(select 1 from player_stats where game=g.id)),sum(exists(select 1 from plays where game=g.id)) from games g where league=? and season=?',i,str(y))[0]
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
     num,latest,partial=rows("select count(*),max(day),sum((select count(distinct side) from player_stats where game=g.id)<2) from games g where league=? and season=?",i,season)[0]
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
   totals=rows('''select l.sport,l.name,count(g.id),max(g.day),sum(exists(select 1 from player_stats where game=g.id)),sum((select count(*) from team_stats where game=g.id and stats!='{}')=2),sum(coalesce(length(g.home)+length(g.away)+length(g.source)+32,0)) from leagues l left join games g on g.league=l.id group by l.id order by l.sport,l.name''')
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
