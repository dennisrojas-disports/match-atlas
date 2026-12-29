import time,sqlite3,json,webbrowser,os,html,csv,io
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import parse_qs,urlsplit,urlencode
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import monitor,threading
monitor.init()
monitor.binit()
monitor.finit()
monitor.iinit()
import sys,subprocess
bg=os.environ.get('ATLAS_BACKGROUND')=='1'
import update
def e(x):return html.escape(str(x if x is not None else '—'))
def table(head,rows):
 return '<div><table><tr>'+''.join('<th>'+e(h)+'</th>' for h in head)+'</tr>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</table></div>'
def sel(k,items,v):
 return '<select name="'+k+'" onchange="this.form.submit()">'+''.join('<option value="'+e(i)+'" '+('selected' if str(i)==v else '')+'>'+e(t)+'</option>' for i,t in items)+'</select>'
top="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Match Atlas 7</title><style>body{font:15px system-ui;background:#f2f5f4;color:#163536;max-width:1120px;margin:3% auto;padding:0 3%}header{background:#113536;color:white;border-radius:18px;padding:22px}small{color:#88e8c4;letter-spacing:2px}h1{margin:6px 0}select,input,button,a{font:inherit;color:#00664f;padding:9px 11px;border:1px solid #ceddda;background:white;border-radius:8px;text-decoration:none;display:inline-block;margin:3px 2px;max-width:100%}a:hover,button:hover,.on{background:#bdf4d9}div{overflow:auto;background:white;border-radius:12px;margin:12px 0}table{border-collapse:collapse;width:100%;text-align:left;white-space:nowrap}td,th{padding:9px;border-bottom:1px solid #e4eeeb}th{background:#dcece5}td a{padding:4px 8px}form,nav{margin:12px 0}p{color:#486763;line-height:1.55}</style><header><small>MATCH ATLAS　 /　 V7</small><h1>Local sports database</h1>Multi-sport historical database</header>"""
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
 out='<h2>'+matchup(c)+'</h2><p>'+game_status(c)+'</p>'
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
 k=q.get('live','all');uid=q.get('event','')
 if k not in monitor.feeds:k='all';uid=''
 day=q.get('date','')
 if day not in [str(monitor.datetime.date.today()-monitor.datetime.timedelta(days=n)) for n in range(2)]:day=''
 ds='&amp;date='+day if day else ''
 out='<h2>Live scoreboard</h2>'+''.join('<a class="'+('on' if code==k and not uid else '')+'" href="?live='+code+ds+'">'+label+'</a>' for code,label in [('all','All')]+[(key,val[0]) for key,val in monitor.feeds.items()])
 out+='<p><a href="?live='+k+'">Current slate</a><a href="?live='+k+'&amp;date='+str(monitor.datetime.date.today()-monitor.datetime.timedelta(days=1))+'">Yesterday</a> ESPN · refreshes every 30 seconds while open. Coverage and clock updates vary. A blank role means unknown.</p>'
 if 'hold' not in q:out+='<meta http-equiv="refresh" content="30">'
 args={key:q[key] for key in ('live','event','date') if key in q}
 if 'hold' not in q:args['hold']='1'
 out+='<a href="?'+e(urlencode(args))+'">'+('Resume refresh' if 'hold' in q else 'Pause refresh')+'</a>'
 def fetch(code):
  try:return monitor.scoreboard(code,uid,day.replace('-',''))
  except Exception as err:return {},0,str(err)
 keys=list(monitor.feeds) if k=='all' else [k]
 games=[];notes=[]
 with monitor.ThreadPoolExecutor(6) as pool:
  for code,(b,stamp,warn) in zip(keys,pool.map(fetch,keys)):
   label=monitor.feeds[code][0]
   when=time.strftime('%H:%M:%S',time.localtime(stamp)) if stamp else 'Unavailable'
   if warn:notes.append(e(label+' · '+warn+' · '+when))
   if not b:continue
   if uid:
    try:return out+'<p>Retrieved '+when+' '+e(warn)+'</p>'+details(b)
    except (KeyError,TypeError,IndexError,AttributeError):return out+'<p>Incomplete event data.</p>'
   if b.get('official'):notes.append(label+' · league fallback, scores only')
   if not b.get('events'):notes.append(label+' · No games returned')
   for ev in b.get('events',[]):
    try:
     c=ev['competitions'][0];state=c['status']['type']['state']
     url='?live='+code+ds+'&amp;event='+e(str(ev['id']))
     title=matchup(c)
     if ev['id']:title='<a href="'+url+'">'+title+'</a>'
     games.append(({'in':0,'pre':1}.get(state,2),ev['date'],[label,e(ev['date'][:16].replace('T',' ')),title,game_status(c),('Cached ' if warn else '')+when]))
    except (KeyError,TypeError,IndexError,AttributeError):continue
 return out+'<p>'+' · '.join(notes)+'</p>'+table(['League','Start UTC','Game · open stats','Status','Retrieved'],[z[2] for z in sorted(games,key=lambda z:z[:2])])
def gapview(db,q,action):
 out='<h2>Player and team coverage</h2>'+action('mend','Retry up to 100 games')+ (action('stopmend','Disable automatic repairs') if monitor.Path('repairs.enabled').exists() else action('automend','Enable automatic repairs'))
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

class App(BaseHTTPRequestHandler):
 def reply(self,b,t='text/html; charset=utf-8'):
  self.send_response(200);self.send_header('Content-Type',t);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def do_POST(self):
  if self.path not in ('/check','/software') or self.headers.get('Host')!='127.0.0.1:'+str(self.server.server_port):return self.send_error(403)
  q=parse_qs(self.rfile.read(min(4096,int(self.headers.get('Content-Length',0)))).decode())
  if q.get('token')!=[monitor.token]:return self.send_error(403)
  v=q.get('action',[''])[0]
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
  if v=='quit':
   if monitor.lock.locked() or update.guard.locked():return self.reply(b'Busy. Finish the sync or update before quitting.')
   self.reply(b'Match Atlas stopped. Reopen using Match Atlas.command.')
   threading.Thread(target=self.server.shutdown).start();return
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
  if u.path=='/soccer':return self.reply(open('Soccer.html','rb').read())
  if u.path!='/':return self.send_error(404)
  db=sqlite3.connect('file:atlas.sqlite?mode=ro',uri=True)
  try:self.render(db,{k:v[0] for k,v in parse_qs(u.query).items()})
  finally:db.close()
 def render(self,db,q):
  def rows(sql,*args):return db.execute(sql,args).fetchall()
  lid=q.get('l','1');lg=rows('select sport,name from leagues where id=?',lid)
  if not lg:return self.send_error(400)
  sport,name=lg[0]
  def link(label,**opts):return '<a href="?'+e(urlencode(dict(q,**opts)))+'">'+e(label)+'</a>'
  page=top+'<nav>'+''.join('<a class="'+('on' if sport==s else '')+'" href="?l='+str(i)+'">'+s+'</a>' for s,i in [('Soccer',1),('Football',100),('Basketball',103),('Baseball',108),('Hockey',107)])+'<a href="/soccer" target="_blank">V4 soccer tools ↗</a></nav>'
  page+='<a href="?live=all">Live scores</a><a href="?gaps=all">Data gaps</a>'
  page+='<a href="/?audit=1" class="on">Coverage & repairs</a> '+e(monitor.message)
  page+='<a href="/?updates=1">Update center · '+e(update.version)+'</a>'

  def action(v,label):
   return '<form method="post" action="/check" style="display:inline"><input type=hidden name=token value="'+monitor.token+'"><button name=action value="'+str(v)+'">'+label+'</button></form>'
  if bg:page+=action('quit','Quit Match Atlas')
  if q.get('live'):return self.reply((page+livepage(q)).encode())
  if q.get('gaps'):return self.reply((page+gapview(db,q,action)).encode())
  if q.get('updates'):
   on=monitor.Path('background.enabled').exists()
   page+='<h2>Run without Terminal</h2><p>'+('Currently detached' if bg else 'Currently attached to Terminal')+' · Changes take effect on next restart. No login item. Bookmark the local address while running. Use Quit Match Atlas before restarting.</p>'+action('foreground' if on else 'background','Disable background mode' if on else 'Enable background mode')
   return self.reply((page+update.page()).encode())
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
  page+='<h2>'+e(name)+' · '+format(count,',')+' games</h2><p>'+e(start)+' — '+e(end)+' · Coverage may have gaps. '+link('Export CSV',csv=1)+'</p>'
  game=q.get('g');match=rows('select day,home,h,a,away from games where league=? and id=?',lid,game)
  if match:
   day,h,x,y,a=match[0];page+=link('Back to results',g='')+'<h2>'+e(h)+' '+str(x)+' – '+str(y)+' '+e(a)+'</h2>'+e(day)
   stats={s:json.loads(v) for s,v in rows('select side,stats from team_stats where game=?',game)}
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
