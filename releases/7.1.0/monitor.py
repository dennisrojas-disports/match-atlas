import sqlite3,os,csv,json,datetime,threading,subprocess,sys,time,urllib.request,io,shutil,secrets
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sources=json.load(open('app/sources.json'))
token=secrets.token_hex(16)
lock=threading.Lock()
message='Ready'
def init():
 if not Path('atlas.sqlite').exists():
  shutil.copyfile('base.sqlite','working.tmp');os.replace('working.tmp','atlas.sqlite')
 with sqlite3.connect('atlas.sqlite') as c:
  c.execute('create table if not exists checks(league integer primary key, checked text,latest text, fixed integer,issue text)')
def readfile(folder,kind):
 url='https://raw.githubusercontent.com/oladeeayo/open-matchday/master/data/'+folder+'/'+kind+'_2627.csv'
 for attempt in range(2):
  try:
   with urllib.request.urlopen(url,timeout=18) as resp:
    raw=resp.read(12000000).decode('utf-8-sig')
   records=list(csv.DictReader(io.StringIO(raw)))
   if not records or not {'home','away','date'}.issubset(records[0]):raise ValueError('invalid data')
   return records
  except Exception:
   if attempt:raise
   time.sleep(1)
def key(r):return r['date'],r['home'],r['away']
def fetch(name):
 dirs,season=sources[name];games={};players={};issues=[]
 for folder in dirs:
  for r in readfile(folder,'results'):
   k=key(r)
   if not all(k) or not r['ft_home'].isdigit() or not r['ft_away'].isdigit():continue
   if datetime.date.fromisoformat(k[0])>datetime.date.today() or any(t.strip().startswith(('=','@','+','-')) for t in k[1:]):continue
   if k in games:raise ValueError('duplicate fixture')
   games[k]=r
  try:
   for r in readfile(folder,'players'):
    k=key(r);s=r['side']
    if k in games and s in ('H','A') and r['team']==k[1 if s=='H' else 2] and r['name']:
     players.setdefault((k,s),{})[r['player_id'] or r['name']]=r
  except Exception:issues.append('Player feed unavailable')
 if not games:raise ValueError('No valid results')
 return season,games,players,issues
fields='shots target possession corners fouls yellow red saves offsides passes passes_acc xg xgot xa big_chances box_shots box_touches'.split()
labels='Shots|On target|Possession %|Corners|Fouls|Yellow|Red|Saves|Offsides|Passes|Accurate passes|xG|xGOT|xA|Big chances|Box shots|Box touches'.split('|')
def apply(c,lid,payload):
 season,games,players,issues=payload
 local={(d,h,a):(id,x,y) for id,d,h,a,x,y in c.execute('select id,day,home,away,h,a from games where league=? and season=?',(lid,season))}
 missing=local.keys()-games.keys()
 if missing:issues.append(str(len(missing))+' local games absent from feed')
 pairs={k[1:] for k in missing}
 fixes=conflicts=0
 for k,r in games.items():
  h,a=int(r['ft_home']),int(r['ft_away'])
  if k in local:
   gid,x,y=local[k]
   if (x,y)!=(h,a):conflicts+=1;continue
  elif k[1:] in pairs:conflicts+=1;continue
  else:
   gid=c.execute("insert into games values(null,?,?,?,?,?,?,?,'open-matchday')",(lid,season,*k,h,a)).lastrowid;fixes+=1
  for side,prefix in [('H','home_'),('A','away_')]:
   args=(gid,side)
   old=c.execute('select stats from team_stats where game=? and side=?',args).fetchone()
   z=json.loads(old[0]) if old else {};before=len(z)
   for field,label in zip(fields,labels):
    v=r.get(prefix+field)
    if v and label not in z:z[label]=v
   if len(z)>before:
    c.execute('insert or replace into team_stats values(?,?,?)',(*args,json.dumps(z)));fixes+=1
   existing={p or n for p,n in c.execute('select player_id,name from player_stats where game=? and side=?',args)}
   for pid,row in players.get((k,side),{}).items():
    if pid in existing:continue
    stats={label:row[f] for label,f in zip('Position Starter Minutes Goals Assists Shots SOT Yellow Red Saves'.split(),'position starter minutes goals assists shots sot yellow red saves'.split()) if row.get(f)}
    if stats:c.execute('insert into player_stats values(?,?,?,?,?)',(*args,row['player_id'],row['name'],json.dumps(stats)));fixes+=1
 gaps=c.execute("""select count(*) from games g where league=? and season=? and ((select count(*) from team_stats where game=g.id and stats!='{}')<2 or (select count(*) from player_stats where game=g.id and side='H')<11 or (select count(*) from player_stats where game=g.id and side='A')<11)""",(lid,season)).fetchone()[0]
 if gaps:issues.append(str(gaps)+' games with partial stats')
 if conflicts:issues.append(str(conflicts)+' score or date conflicts')
 return max(k[0] for k in games),fixes,', '.join(set(issues))
def run(ids):
 global message
 if not lock.acquire(False):return
 try:
  c=sqlite3.connect('atlas.sqlite',timeout=30)
  jobs=[(i,n) for i,n in c.execute('select id,name from leagues') if n in sources and i in ids]
  shutil.copyfile('atlas.sqlite','before-check.tmp');os.replace('before-check.tmp','before-check.sqlite')
  changed=problems=0
  with ThreadPoolExecutor(3) as pool:
   work=[(i,n,pool.submit(fetch,n)) for i,n in jobs]
   for j,(i,n,f) in enumerate(work):
    message=f'Checking {j+1}/{len(work)} · {n}'
    try:
     payload=f.result()
     with c:latest,fixed,issue=apply(c,i,payload)
    except Exception as err:latest,fixed,issue=None,0,'Check failed · '+str(err)[:100]
    with c:c.execute('insert or replace into checks values(?,?,?,?,?)',(i,datetime.datetime.now().isoformat(timespec='minutes'),latest,fixed,issue))
    changed+=fixed;problems+=bool(issue)
  c.close()
  message=f'{len(jobs)} checked · {changed} records repaired or added · {problems} feeds need review'
  if sys.platform=='darwin' and (changed or problems):
   subprocess.run(['osascript','-e','display notification "'+message+'" with title "Match Atlas coverage"'],check=False)
 except Exception as err:message='Check stopped · '+str(err)
 finally:lock.release()
def schedule():
 while True:
  if Path('daily.enabled').exists():
   with sqlite3.connect('atlas.sqlite') as c:
    due={r[0] for r in c.execute("select id,name from leagues left join checks on id=checks.league where checked is null or julianday('now','localtime')-julianday(checked)>=1") if r[1] in sources}
   if due:run(due)
  time.sleep(900)

# SportsDataverse seasonal box scores. Keep the working database on the user's Mac.
from collections import Counter,defaultdict
basket={103:('nba',2027),104:('wnba',2026)}
bstatus='Ready'
def binit():
 with sqlite3.connect('atlas.sqlite') as db:
  db.execute('create table if not exists hoops(league integer, year integer, checked text, issue text, primary key(league,year))')
def download_box(l,y,k):
 u=f'https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_{l}_{k}_boxscores/{k}_box_{y}.csv'
 for attempt in range(2):
  try:
   with urllib.request.urlopen(u,timeout=100) as r:
    raw=r.read(40000001)
   if len(raw)>40000000:raise ValueError('Unexpected size')
   return raw.decode('utf-8-sig')
  except Exception:
   if attempt:raise
   time.sleep(2)
def bseason(c,i,y):
 l,end=basket[i]
 season=str(y) if i==104 else str(y-1)+'-'+str(y)[2:]
 teams=defaultdict(dict);people=defaultdict(dict);freq=Counter()
 def records(kind):
  for r in csv.DictReader(io.StringIO(download_box(l,y,kind))):
   if r['season']==str(y) and r['season_type'] in ('2','3','5'):yield r
 for r in records('team'):
  if r['team_score'].isdigit() and r['team_home_away'] in ('home','away'):
   teams[r['game_id']][r['team_home_away']]=r;freq[r['team_id']]+=1
 common='assists rebounds steals blocks turnovers field_goals_made field_goals_attempted three_point_field_goals_made three_point_field_goals_attempted free_throws_made free_throws_attempted fouls'.split()
 def pack(row,player):
  fields=(['minutes','points'] if player else ['team_score'])+common+(['plus_minus','starter','athlete_position_abbreviation'] if player else ['points_in_paint','fast_break_points'])
  keys=('Min PTS' if player else 'PTS')+' AST REB STL BLK TO FGM FGA 3PM 3PA FTM FTA PF '+('PlusMinus Starter Pos' if player else 'Paint FastBreak')
  d={k:row.get('total_rebounds' if not player and f=='rebounds' else f) for k,f in zip(keys.split(),fields)}
  return json.dumps({k:v for k,v in d.items() if v not in ('',None,'NA','NaN')},separators=(',',':'))
 for p in records('player'):
  if p['did_not_play'].lower() in ('true','1') or not p['athlete_id'] or not p['athlete_display_name']:continue
  if p['points'].isdigit():people[p['game_id'],p['team_id']][p['athlete_id']]=(p['athlete_display_name'],pack(p,True),int(p['points']))
 if not people or len(teams)<20:raise ValueError('Incomplete release')
 issues=Counter();seen=set()
 for key,pair in teams.items():
  if len(pair)!=2:issues['unpaired']+=1;continue
  a,b=pair['home'],pair['away']
  if min(freq[a['team_id']],freq[b['team_id']])<10:continue
  d=datetime.date.fromisoformat(a['game_date'])
  h,v=int(a['team_score']),int(b['team_score'])
  if d>datetime.date.today() or a['game_date']!=b['game_date'] or h==v or min(h,v)<1 or a['opponent_team_id']!=b['team_id'] or b['opponent_team_id']!=a['team_id']:
   issues['invalid']+=1;continue
  k=(i,str(d),a['team_display_name'],b['team_display_name'])
  if any(not t or t.startswith(('=','@','+','-')) for t in k[2:]):continue
  seen.add(k)
  row=c.execute('select id,h,a from games where league=? and day=? and home=? and away=?',k).fetchone()
  if row and row[1:]!=(h,v):issues['score conflicts']+=1;continue
  g=row[0] if row else c.execute('insert into games values(null,?,?,?,?,?,?,?,?)',(i,season,*k[1:],h,v,'SportsDataverse '+key)).lastrowid
  for side,r in [('H',a),('A',b)]:
   c.execute('insert or replace into team_stats values(?,?,?)',(g,side,pack(r,False)))
   ps=people[key,r['team_id']]
   if len(ps)<5 or sum(z[2] for z in ps.values())!=int(r['team_score']):
    issues['player totals']+=1;continue
   c.execute('delete from player_stats where game=? and side=?',(g,side))
   c.executemany('insert into player_stats values(?,?,?,?,?)',[(g,side,l+':'+pid,n,s)for pid,(n,s,_) in ps.items()])
 if not seen:raise ValueError('No valid games')
 old=set(c.execute('select league,day,home,away from games where league=? and season=?',(i,season)))
 if old-seen:issues['missing from release']=len(old-seen)
 return ', '.join(str(n)+' '+k for k,n in issues.items())
def basketball(full=True):
 global bstatus
 if not lock.acquire(False):bstatus='Another sync is running. Retry when complete.';return
 try:
  c=sqlite3.connect('atlas.sqlite',timeout=30)
  with sqlite3.connect('basket-backup.sqlite') as backup:c.backup(backup)
  alerts=0
  for delta in range(6 if full else 1):
   for i,(l,end) in basket.items():
    y=end-delta
    if delta and c.execute("select 1 from hoops where league=? and year=? and issue=''",(i,y)).fetchone():continue
    bstatus='Importing '+l.upper()+' · season ending '+str(y)
    try:
     with c:issue=bseason(c,i,y)
    except Exception as err:issue='Retry · '+str(err)[:120]
    alerts+=bool(issue)
    with c:c.execute('insert or replace into hoops values(?,?,?,?)',(i,y,datetime.datetime.now().isoformat(timespec='minutes'),issue))
  c.close();bstatus='Sync finished · '+str(alerts)+' seasons flagged for review'
  if alerts and sys.platform=='darwin':subprocess.run(['osascript','-e','display notification "'+bstatus+'" with title "Match Atlas basketball"'],check=False)
 except Exception as err:bstatus='Import failed · '+str(err)
 finally:lock.release()
def bdaily():
 while True:
  if Path('basket.enabled').exists() and not lock.locked():
   with sqlite3.connect('atlas.sqlite') as c:
    if any(not c.execute("select 1 from hoops where league=? and year=? and julianday('now','localtime')-julianday(checked)<1",(i,y)).fetchone() for i,(_,y) in basket.items()):basketball(False)
  time.sleep(1800)
