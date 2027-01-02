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
 gaps=c.execute("""select count(*) from games g where league=? and season=? and ((select count(*) from team_stats where game=+g.id and stats!='{}')<2 or (select count(*) from player_stats where game=+g.id and side='H')<11 or (select count(*) from player_stats where game=+g.id and side='A')<11)""",(lid,season)).fetchone()[0]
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
college_basket={105:('mens_college_basketball',2027),106:('womens_college_basketball',2027)}
def college_rows(l,y,k):
 import tempfile
 root='https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_'+l
 url=root+(f'_standings/standings_{y}.csv' if k=='stand' else f'_{k}_boxscores/{k}_box_{y}.csv')
 with tempfile.TemporaryFile() as f:
  for attempt in range(2):
   try:
    f.seek(0);f.truncate()
    with urllib.request.urlopen(url,timeout=150) as response:
     while True:
      part=response.read(1048576)
      if not part:break
      f.write(part)
      if f.tell()>200000000:raise ValueError('Basketball archive too large')
     if f.tell()<1000 or f.tell()!=int(response.headers.get('Content-Length',f.tell())):raise ValueError('Incomplete download')
    break
   except Exception:
    if attempt:raise
    time.sleep(3)
  f.seek(0)
  yield from csv.DictReader(io.TextIOWrapper(f,encoding='utf-8-sig'))
def bseason(c,i,y):
 nc=i in college_basket
 l,end=(college_basket if nc else basket)[i]
 if nc:
  members={r['team_id'] for r in college_rows(l,y,'stand') if r['season']==str(y)}
  if len(members)<320:raise ValueError('Incomplete standings')
 season=str(y) if i==104 else str(y-1)+'-'+str(y)[2:]
 teams=defaultdict(dict);people=defaultdict(dict);freq=Counter()
 def records(kind):
  for r in (college_rows(l,y,kind) if nc else csv.DictReader(io.StringIO(download_box(l,y,kind)))):
   if nc and (r['team_id'] not in members or r['opponent_team_id'] not in members):continue
   if r['season']==str(y) and r['season_type'] in ('2','3','5'):yield r
 for r in records('team'):
  if r['team_score'].isdigit() and r['team_home_away'] in ('home','away'):
   teams[r['game_id']][r['team_home_away']]=r;freq[r['team_id']]+=1
 common='assists rebounds steals blocks turnovers field_goals_made field_goals_attempted three_point_field_goals_made three_point_field_goals_attempted free_throws_made free_throws_attempted fouls'.split()
 def pack(row,player):
  fields=(['minutes','points'] if player else ['team_score'])+common+(['plus_minus','starter','athlete_position_abbreviation'] if player else ['points_in_paint','fast_break_points'])
  keys=('Min PTS' if player else 'PTS')+' AST REB STL BLK TO FGM FGA 3PM 3PA FTM FTA PF '+('PlusMinus Starter Pos' if player else 'Paint FastBreak')
  if i==103 and not player:
   fields+=['offensive_rebounds','defensive_rebounds','total_turnovers','largest_lead','turnover_points']
   keys+=' OREB DREB TotalTO LargestLead TurnoverPoints'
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
  if not nc and min(freq[a['team_id']],freq[b['team_id']])<10:continue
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
 if nc and len(seen)<(1500 if y==end else 4500):raise ValueError('Incomplete season file')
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

import gzip,collections,re
from zoneinfo import ZoneInfo
football_state='Ready'
football_busy=False
def finit():
 with sqlite3.connect('atlas.sqlite') as db:
  db.executescript('''create table if not exists football_health(kind text,year integer,checked text,issue text,primary key(kind,year));
  create table if not exists plays(game integer primary key, data blob);
  create index if not exists p_side on player_stats(game,side);''')
def sourcefile(url):
 for retry in range(2):
  try:
   with urllib.request.urlopen(url,timeout=150) as r:raw=r.read(110000001)
   if not 100<len(raw)<=110000000:raise ValueError('Unexpected download size')
   return raw
  except Exception:
   if retry:raise
   time.sleep(2)
def stream(url):
 raw=sourcefile(url)
 f=io.BytesIO(raw)
 if url.endswith('.gz'):f=gzip.GzipFile(fileobj=f)
 yield from csv.DictReader(io.TextIOWrapper(f,encoding='utf-8-sig'),skipinitialspace=True)
def compact(d):return json.dumps({k:v for k,v in d.items() if v not in ('','NA',None)},separators=(',',':'))
def addgame(c,i,y,d,a,b,h,v,src):
 row=c.execute('select id,h,a from games where league=? and day=? and home=? and away=?',(i,d,a,b)).fetchone()
 if row:return row[0] if (int(h),int(v))==row[1:] else None
 return c.execute('insert into games values(null,?,?,?,?,?,?,?,?)',(i,str(y),d,a,b,int(h),int(v),src)).lastrowid
def sidesave(c,g,s,d):
 old=c.execute('select stats from team_stats where game=? and side=?',(g,s)).fetchone()
 c.execute('insert or replace into team_stats values(?,?,?)',(g,s,compact({**(json.loads(old[0]) if old else {}),**d})))
def saveplayers(c,groups,minimum):
 for (g,s),people in groups.items():
  if len(people)<minimum:continue
  old=c.execute('select count(*) from player_stats where game=? and side=?',(g,s)).fetchone()[0]
  if old>len(people):continue
  c.execute('delete from player_stats where game=? and side=?',(g,s))
  c.executemany('insert into player_stats values(?,?,?,?,?)',[(g,s,pid,n,compact(z)) for pid,(n,z) in people.items()])
def storeplays(c,logs):
 for g,lines in logs.items():
  if len(lines)<5:continue
  c.execute('insert or replace into plays values(?,?)',(g,gzip.compress(json.dumps(lines,separators=(',',':')).encode(),2)))
def nfl(c,y):
 root='https://github.com/nflverse/nflverse-data/releases/download/'
 def rows(k,f=None):return stream(root+k+'/'+(f or k)+'_'+str(y)+'.csv.gz')
 games={};sides={};weekly={};info={};issues=[]
 for r in stream('https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv'):
  if r['season']!=str(y) or not all(r[k].isdigit() for k in ('home_score','away_score')):continue
  g=addgame(c,100,y,r['gameday'],r['home_team'],r['away_team'],r['home_score'],r['away_score'],'nflverse')
  if not g:issues.append('score conflict');continue
  gid=r['game_id'];games[gid]=g
  for side in ('home','away'):
   t=r[side+'_team'];k=(g,side[0].upper());sides[gid,t]=weekly[t,r['week']]=k
   info[k]={'Week':r['week'],'Stage':r['game_type'],'Stadium':r['stadium'],'Roof':r['roof'],'Temp °F':r['temp'],'Wind mph':r['wind'],'Starting QB':r[side+'_qb_name'],'Rest days':r[side+'_rest'],'Coach':r[side+'_coach']}
 if len(games)<10:raise ValueError('Schedule unavailable')
 groups=defaultdict(dict);aliases={}
 def norm(s):return re.sub('[^a-z]','',s.lower())
 fields='position completions attempts passing_yards passing_tds passing_interceptions carries rushing_yards rushing_tds targets receptions receiving_yards receiving_tds def_tackles_solo def_sacks def_interceptions def_qb_hits def_pass_defended'.split()
 labels='Pos Cmp Att PassY PassTD INT Carries RushY RushTD Targets Rec RecY RecTD Solo Sacks DefINT QBHits PD'.split()
 for r in rows('stats_player','stats_player_week'):
  k=sides.get((r['game_id'],r['team']))
  if not k:continue
  pid=r['player_id'];name=r['player_display_name'] or r['player_name']
  if not pid or not name:continue
  groups[k][pid]=(name,dict(zip(labels,[r.get(f) for f in fields])))
  alias=(k,norm(name));aliases[alias]=pid if alias not in aliases else None
 if not groups:raise ValueError('No matched player rows')
 def opt(k):
  try:yield from rows(k)
  except Exception:issues.append(k+' unavailable')
 for r in opt('snap_counts'):
  k=sides.get((r['game_id'],r['team']))
  if not k:continue
  pid=aliases.get((k,norm(r['player']))) or 'pfr:'+r['pfr_player_id']
  record=groups[k].setdefault(pid,(r['player'],{'Pos':r['position']}))[1]
  record.update(OffSnaps=r['offense_snaps'],DefSnaps=r['defense_snaps'],STSnaps=r['st_snaps'])
 if y>=2023:
  reports=defaultdict(list)
  for r in opt('injuries'):
   k=weekly.get((r['team'],r['week']))
   if not k or not r['report_status']:continue
   reports[k].append(r['full_name']+' '+r['report_status'])
   if r['gsis_id'] in groups[k]:groups[k][r['gsis_id']][1]['Status']=r['report_status']
  for k,v in reports.items():info[k]['Injury report']=', '.join(v)
 if y>=2024:
  depth={}
  for r in opt('depth_charts'):
   if y==2024:
    k=weekly.get((r['club_code'],r['week']))
    if k and r['gsis_id'] in groups[k]:groups[k][r['gsis_id']][1]['Depth']=r['depth_team']
   elif r.get('gsis_id') and r.get('pos_rank'):
    key=r['team'],r['gsis_id'];v=(r['dt'],r['pos_abb']+' '+r['pos_rank'])
    if key not in depth or depth[key][0]<v[0]:depth[key]=v
  for (gid,t),k in sides.items():
   for pid,(_,z) in groups[k].items():
    if (t,pid) in depth:
     dt,pos=depth[t,pid];z['Depth '+dt[:10]]=pos
 logs=defaultdict(list);rz=defaultdict(Counter)
 for r in optional_plays(rows,issues):
  gid=r['game_id'];g=games.get(gid)
  if not g:continue
  logs[g].append([r['qtr'],r['time'],r['posteam'],r['down'],r['ydstogo'],r['yardline_100'],r['desc']])
  k=sides.get((gid,r['posteam']))
  if k and r['yardline_100'].isdigit() and 0<int(r['yardline_100'])<=20 and r['play_type'] in ('run','pass'):
   rz[k]['RZ plays']+=1
   if r['touchdown']=='1' and r.get('td_team')==r['posteam']:rz[k]['RZ TD']+=1
 for k,v in info.items():sidesave(c,*k,{**v,**rz[k]})
 storeplays(c,logs);saveplayers(c,groups,5)
 if len(logs)<len(games):issues.append(str(len(games)-len(logs))+' games without plays')
 return ', '.join(set(issues))
def optional_plays(rows,issues):
 try:yield from rows('pbp','play_by_play')
 except Exception:issues.append('plays unavailable')
def wide91(y):
 url=f'https://github.com/sportsdataverse/sportsdataverse-data/releases/download/cfb_schedules/cfb_schedules_{y}.csv.gz'
 rows=list(stream(url))
 if len(rows)<800:raise ValueError('Incomplete college schedule')
 return rows

def college(c,y):
 root='https://raw.githubusercontent.com/sportsdataverse/cfbfastR-data/main/'
 ids={};info={};issues=[];allids=set()
 def add(r,i,src):
  d=datetime.datetime.fromisoformat(r['start_date'].replace('Z','+00:00')).astimezone(ZoneInfo('America/New_York')).date()
  a,b=r['home_team'],r['away_team']
  if not r['home_points'].isdigit() or not r['away_points'].isdigit() or d>datetime.date.today():return
  g=addgame(c,i,y,str(d),a,b,r['home_points'],r['away_points'],src)
  if not g:issues.append('score conflict');return
  ids[r['game_id']]=g,a,b
  for s in ['H','A']:info[g,s]={'Week':r['week'],'Venue':r['venue'],'Neutral':r['neutral_site']}
 for r in stream(root+f'schedules/csv/cfb_schedules_{y}.csv'):
  allids.add(r['game_id'])
  if r['completed'].upper()!='TRUE':continue
  div={r['home_division'],r['away_division']}
  if div.intersection({'fbs','fcs'}):add(r,101 if 'fbs' in div else 102,'cfbfastR')
 try:
  wide=wide91(y)
 except Exception as exc:issues.append('FCS schedule unavailable '+str(exc)[:70])
 else:
  for r in wide:
   if r['game_id'] in allids or r['completed'].lower()!='true' or r['home_division']!='fcs' or r['away_division']!='fcs':continue
   allids.add(r['game_id']);add(r,102,'SportsDataverse '+r['game_id'])
 if len(ids)<100:raise ValueError('Incomplete college schedule')
 groups=defaultdict(dict);logs=defaultdict(list);seen=set();rz=Counter()
 for r in stream(root+f'player_stats/csv/player_stats_{y}.csv'):
  if r['game_id'] not in ids:continue
  g,a,b=ids[r['game_id']]
  if r['team'] not in (a,b):continue
  uniq=(g,r['play_id'])
  if uniq in seen:continue
  seen.add(uniq)
  side='H' if r['team']==a else 'A'
  def credit(f,label,defense=False,yards=None):
   pid=r.get(f+'_player_id','');name=r.get(f+'_player','')
   if pid in ('','NA') or name in ('','NA'):return False
   s=('A' if side=='H' else 'H') if defense else side
   z=groups[g,s].setdefault('cfb:'+pid,(name,Counter()))[1];z[label]+=1
   value=r.get(f+'_yds','')
   if yards and value.lstrip('-').isdigit():z[yards]+=int(value)
   return True
  comp=credit('completion','Cmp',yards='PassY');rush=credit('rush','Carries',yards='RushY')
  credit('reception','Rec',yards='RecY');credit('target','Targets');credit('interception','DefINT',True);credit('sack','Sacks',True)
  for field in ['completion','incompletion','interception_thrown']:
   if credit(field,'Att'):
    if field=='interception_thrown':credit(field,'INT')
    break
  td=r.get('touchdown_player_id','NA')
  if td not in ('NA',''):
   if comp and td==r.get('reception_player_id'):credit('completion','PassTD');credit('reception','RecTD')
   elif rush and td==r.get('rush_player_id'):credit('rush','RushTD')
  if r['yards_to_goal'].isdigit() and 0<int(r['yards_to_goal'])<=20:rz[g,side]+=1
  desc=' · '.join(r[f+'_player']+' '+f for f in ('completion','reception','rush','sack','interception','touchdown','incompletion') if r.get(f+'_player','NA') not in ('NA',''))
  if desc:logs[g].append([r['period'],r['clock_minutes']+':'+r['clock_seconds'].zfill(2),r['team'],r['down'],r['distance'],r['yards_to_goal'],desc])
 for k,z in info.items():
  if k in rz:z['RZ recorded events']=rz[k]
  sidesave(c,*k,z)
 saveplayers(c,groups,1);storeplays(c,logs)
 if not groups:issues.append('no matching players')
 return ', '.join(set(issues))
def football(full=True):
 global football_state,football_busy
 if not lock.acquire(False):football_state='Sync busy. Retry after the current sync.';return
 football_busy=True
 try:
  c=sqlite3.connect('atlas.sqlite',timeout=60)
  with sqlite3.connect('football-backup.sqlite') as backup:c.backup(backup)
  alerts=0
  for y in range(2026,2020 if full else 2025,-1):
   for fn in [nfl,college]:
    name=fn.__name__
    if y!=2026 and (name!="college" or c.execute("select count(*) from games where league=102 and season=?",(str(y),)).fetchone()[0]>={2021:635,2022:644,2023:634,2024:689,2025:691}.get(y,0)) and c.execute("select 1 from football_health where kind=? and year=? and issue=''",(name,y)).fetchone():continue
    football_state='Importing '+name.upper()+' · '+str(y)
    try:
     with c:issue=fn(c,y)
    except Exception as err:issue='Failed · '+str(err)[:100]
    alerts+=bool(issue)
    with c:c.execute('insert or replace into football_health values(?,?,?,?)',(name,y,datetime.datetime.now().isoformat(timespec='minutes'),issue))
  c.close();football_state='Football sync finished · '+str(alerts)+' source warnings'
  if alerts and sys.platform=='darwin':subprocess.run(['osascript','-e','display notification "'+football_state+'" with title "Match Atlas"'],check=False)
 except Exception as error:football_state='Sync interrupted · '+str(error)
 finally:football_busy=False;lock.release()
def fdaily():
 while True:
  if Path('football.enabled').exists() and not lock.locked():
   with sqlite3.connect('atlas.sqlite') as c:
    if c.execute("select count(*) from football_health where year=2026 and julianday('now','localtime')-julianday(checked)<1").fetchone()[0]<2:football(False)
  time.sleep(1800)

import zipfile
def mlb(c,y):
 raw=sourcefile(f'https://www.retrosheet.org/downloads/{y}/{y}csvs.zip')
 z=zipfile.ZipFile(io.BytesIO(raw))
 def read(t):
  with z.open(str(y)+t+'.csv') as f:
   yield from csv.DictReader(io.TextIOWrapper(f,encoding='latin1'))
 names={r['id']:r['first']+' '+r['last'] for r in read('allplayers')}
 games={};groups={};teams=set();issues=0
 for r in read('gameinfo'):
  if r['gametype'] not in ('regular','wildcard','divisionseries','lcs','worldseries','playoff'):continue
  day=datetime.datetime.strptime(r['date'],'%Y%m%d').date().isoformat()
  name=r['hometeam']+(' G'+r['number'] if r['number'] not in ('','0') else '')
  g=addgame(c,108,y,day,name,r['visteam'],r['hruns'],r['vruns'],'Retrosheet '+r['gid'])
  if g:games[r['gid']]=g
  else:issues+=1
 if len(games)<2300:raise ValueError('Incomplete MLB archive')
 for t in ['teamstats','batting','pitching']:
  for r in read(t):
   if r['stattype']!='value' or r['gid'] not in games:continue
   k=games[r['gid']],{'h':'H','v':'A'}[r['vishome']]
   data={a.upper():b for a,b in r.items() if a.startswith(('b_','p_','d_')) and a not in ('b_lp','b_seq','p_seq')}
   if t=='teamstats':sidesave(c,*k,data);teams.add(k)
   else:
    pid=r['id']
    groups.setdefault(k,{}).setdefault(pid,(names.get(pid,pid),{}))[1].update(data)
 saveplayers(c,groups,9)
 missing=2*len(games)-sum(k in teams and len(v)>=9 for k,v in groups.items())
 return f'{missing} partial sides, {issues} conflicts' if missing or issues else ''
ice_state='Ready'
ice_busy=False
def iinit():
 with sqlite3.connect('atlas.sqlite') as c:
  c.execute('create table if not exists ice_health(kind text,year integer,checked text,issue text,primary key(kind,year))')
  c.execute('create table if not exists nhl_week(day text primary key,checked text)')
def nhlfile(url):
 return sourcefile(urllib.request.Request(url,headers={'User-Agent':'MatchAtlas/7.3.1 (+https://github.com/dennisrojas-disports/match-atlas)','Accept':'application/json'}))
def nhlweek(c,y,d):
 week=json.loads(nhlfile('https://api-web.nhle.com/v1/schedule/'+str(d)))['gameWeek']
 if len(week)!=7 or week[0]['date']!=str(d):raise ValueError('Invalid NHL schedule')
 for day in week:
  for r in day['games']:
   if r['gameType'] not in (2,3) or int(r['season'])//10000!=y or r['gameState'] not in ('OFF','FINAL'):continue
   h,a=r['homeTeam'],r['awayTeam']
   if not addgame(c,107,y,day['date'],h['abbrev'],a['abbrev'],h['score'],a['score'],'NHL '+str(r['id'])):raise ValueError('Score conflict '+day['date'])
 c.execute('insert or replace into nhl_week values(?,?)',(str(d),str(datetime.date.today())))
def nhlget(row):
 g,src,home,away,h,a=row
 uid=int(src.split()[1])
 b=json.loads(nhlfile(f'https://api-web.nhle.com/v1/gamecenter/{uid}/boxscore'))
 if b['id']!=uid:raise ValueError('Incorrect NHL report')
 return b
def nhlbox(c,row,b):
 g,src,home,away,h,a=row
 groups={}
 for side,key,name,score in [('H','homeTeam',home,h),('A','awayTeam',away,a)]:
  t=b[key]
  if t['abbrev']!=name or t['score']!=score:raise ValueError('NHL score mismatch')
  sidesave(c,g,side,{'Goals':score,'Shots':t.get('sog')})
  people=groups[g,side]={}
  for pos in ('forwards','defense','goalies'):
   for p in b['playerByGameStats'][key][pos]:
    people[str(p['playerId'])]=(p['name']['default'],{k:v for k,v in p.items() if k not in ('playerId','name')})
  if len(people)<16:raise ValueError('Incomplete NHL roster')
 saveplayers(c,groups,16)
NHL_PENDING="""select id,source,home,away,h,a from games g where league=107 and source like 'NHL %' and ((select count(*) from player_stats where game=+g.id and side='H')<16 or (select count(*) from player_stats where game=+g.id and side='A')<16 or (select count(*) from team_stats where game=+g.id)<2) order by day desc"""
pause=threading.Event()
def ice(auto=False):
 global ice_state,ice_busy
 if not lock.acquire(False):ice_state='Another sync is running. Retry later.';return
 ice_busy=True;fast=False;c=None;step="Open database"
 try:
  c=sqlite3.connect('atlas.sqlite',timeout=60)
  if not Path("ice-backup.sqlite").exists() or time.time()-Path("ice-backup.sqlite").stat().st_mtime>86400:
   step='Backup'
   from contextlib import closing
   with closing(sqlite3.connect("ice-backup.tmp")) as backup:c.backup(backup)
   os.replace('ice-backup.tmp','ice-backup.sqlite')
  step='Configure NHL and MLB journal'
  mode=c.execute('pragma journal_mode').fetchone()[0]
  if mode=='delete':
   mode=c.execute('pragma journal_mode=truncate').fetchone()[0]
   c.execute('pragma synchronous=EXTRA')
  step='Check seasons'
  warnings=0
  for y in range(2026,2020,-1):
   if c.execute("select 1 from ice_health where kind='MLB' and year=? and issue=''",(y,)).fetchone():continue
   ice_state=step=f'MLB · {y}'
   try:
    with c:issue=mlb(c,y)
   except sqlite3.Error:raise
   except Exception as err:issue=str(err)[:120] or 'Failed'
   warnings+=bool(issue)
   with c:c.execute("insert or replace into ice_health values('MLB',?,?,?)",(y,str(datetime.date.today()),issue))
  today=datetime.date.today()
  for y in range(2026,2020,-1):
   d=datetime.date(y,10,1);dates=[]
   while d<=min(today,datetime.date(y+1,6,30)):
    dates.append(d);d+=datetime.timedelta(days=7)
   issue=''
   for d in reversed(dates):
    if c.execute('select 1 from nhl_week where day=? and checked>=?',(str(d),str(min(today,d+datetime.timedelta(days=9))))).fetchone():continue
    ice_state=step='NHL schedule · '+str(d)
    try:
     with c:nhlweek(c,y,d)
    except sqlite3.Error:raise
    except Exception as err:issue=str(d)+' '+str(err)[:90];break
    time.sleep(.35)
   if not issue and today>datetime.date(y+1,7,1) and c.execute('select count(*) from games where league=107 and season=?',(str(y),)).fetchone()[0]<1300:issue='Low season count'
   warnings+=bool(issue)
   step=f'NHL {y} coverage'
   previous=c.execute("select checked,issue from ice_health where kind='NHL' and year=?",(y,)).fetchone()
   if previous!=(str(today),issue):
    with c:
     step=f'Write NHL {y} coverage'
     if previous:
      c.execute("update ice_health set checked=?,issue=? where kind='NHL' and year=?",(str(today),issue,y))
     else:
      c.execute("insert into ice_health values('NHL',?,?,?)",(y,str(today),issue))
     step=f'Commit NHL {y} coverage'
  Path('nhl-schedule.checked').touch()
  pending=c.execute(NHL_PENDING).fetchall()
  for season in (2022,2023,2024):
   if pause.is_set():break
   mark=Path(f'nhl-archive-{season}.checked')
   if mark.exists() and time.time()-mark.stat().st_mtime<86400:continue
   if not any(row[1].startswith('NHL '+str(season-1)) for row in pending):continue
   ice_state=step=f'Checking fastRhockey archive · {season-1}–{season}'
   try:
    with c:archive_import(c,season,pending)
   except sqlite3.Error:raise
   except Exception as err:
    with open('sync-errors.log','a') as out:print(datetime.datetime.now(),step,str(err),'using NHL fallback',file=out)
   mark.touch()
  pending=c.execute(NHL_PENDING).fetchall()
  left=len(pending);fails=0;started=time.monotonic();done=0
  total=c.execute('select count(*) from games where league=107').fetchone()[0]
  with ThreadPoolExecutor(max_workers=5) as pool:
   width=2;i=0
   while i<min(100,len(pending)):
    before=warnings
    if i and (pause.is_set() or (auto and not Path('ice.enabled').exists())):break
    jobs=[(row,pool.submit(nhlget,row)) for row in pending[i:min(i+width,100)]]
    i+=len(jobs)
    for row,job in jobs:
     step='Download '+row[1]
     try:
      data=job.result()
      step='Save '+row[1]
      with c:
       nhlbox(c,row,data)
       step='Commit '+row[1]
      left-=1;done+=1;fails=0
     except (sqlite3.Error,OSError) as err:
      if step.startswith(('Save','Commit')):raise
      warnings+=1;fails+=1
      if fails>=3 or getattr(err,'code',0) in (403,429):raise
     except Exception:
      warnings+=1;fails+=1
      if fails>=3:raise
     elapsed=time.monotonic()-started
     eta=f' · about {max(1,round(left*elapsed/done/60))} min left' if done>=6 and left else ''
     ice_state=f'NHL · {total-left:,} of {total:,} reports saved'+(f' · {done*60/max(elapsed,.1):.1f} games/min' if done>=6 else '')+eta
    width=min(5,width+1) if warnings==before else 1
    time.sleep(1 if warnings==before else 4)
  step='Coverage check'
  if done and not fails and left and done==100:fast=True
  total=c.execute('select count(*) from games where league=107').fetchone()[0]
  gaps=c.execute("select count(*) from ice_health where kind='NHL' and issue!=''").fetchone()[0]
  c.close()
  ice_state=(f'NHL schedules incomplete · {gaps} seasons flagged · ' if gaps else '')+(f'{total} NHL games · {left} reports pending' if total else 'No NHL games imported · check coverage')+f' · {warnings} warnings'
  if warnings and sys.platform=='darwin':subprocess.run(['osascript','-e','display notification "Review NHL and MLB coverage" with title "Match Atlas"'],check=False)
 except Exception as err:
  import traceback
  ice_state=f"Sync interrupted · {step} · {getattr(err,'sqlite_errorname',type(err).__name__)} · {err}"
  try:
   with open('sync-errors.log','a') as out:
    print(datetime.datetime.now(),ice_state,file=out)
    print('SQLite',sqlite3.sqlite_version,'Python',sys.version.split()[0],'code',getattr(err,'sqlite_errorcode','unavailable'),'journal',locals().get('mode','unknown'),file=out)
    traceback.print_exc(file=out)
    print('Free MiB',shutil.disk_usage('.').free//1048576,file=out)
    for path in Path('.').glob('atlas.sqlite*'):
     st=path.stat()
     print(path.name,st.st_size,oct(st.st_mode & 0o777),file=out)
  except OSError:pass
  fast=False
 finally:
  try:
   if c:c.close()
  finally:ice_busy=False;lock.release()
 return fast
def idaily():
 global ice_state
 while True:
  delay=15
  try:
   if Path('ice.enabled').exists() and not pause.is_set() and not lock.locked():
    from contextlib import closing
    with closing(sqlite3.connect('atlas.sqlite',timeout=30)) as c:
     due=c.execute("select count(*) from ice_health where kind='NHL' and checked=date('now','localtime')").fetchone()[0]<6 or c.execute(NHL_PENDING+' limit 1').fetchone()
     if not due and c.execute("select 1 from ice_health where issue!='' limit 1").fetchone():
      stamp=Path('nhl-schedule.checked')
      due=not stamp.exists() or time.time()-stamp.stat().st_mtime>3600
    delay=(3 if ice(True) else 600) if due else 600
  except Exception as err:
   ice_state='Retry in 10 minutes · '+str(err);delay=600
  time.sleep(delay)

archive_hash={'player2022': 'c37acf46ae07e13142cd78643fffdc2a640b2a3a4f897dab06cfaa9bb33ecad1', 'team2024': '1034b1c1e7f234d57162682b113de9d4b1773d83fbfbf636ba8fc98ffc34d77c', 'team2022': '0f3ed7ab510819d22cb86f006e95e40ae3266bd1489dd6db6761431deaa05eea', 'player2023': 'd902653ece88786edfa9356d8875225fbf17d50d4163fc8b16782925585d73f2', 'team2023': 'fa72b4c341371124372e0d680f6cfe29eca3634a49e17310d9e5119ad3873233', 'player2024': '92fd0f948cf507cde62eb09a54f6a6ce18d4b1b0614fc6e1b6adc9de04f49fee'}

def archive_rows(kind,y):
 import hashlib
 url=f'https://raw.githubusercontent.com/sportsdataverse/fastRhockey-data/main/nhl/{kind}_box/csv/{kind}_box_{y}.csv.gz'
 raw=sourcefile(url)
 if hashlib.sha256(raw).hexdigest()!=archive_hash[kind+str(y)]:raise ValueError('Archive revision changed')
 return csv.DictReader(io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(raw)),encoding='utf-8-sig'))
def archive_import(c,y,pending):
 wanted={src[4:]:row for row in pending for src in [row[1]] if src.startswith('NHL '+str(y-1))}
 if not wanted:return 0
 teams={};groups={}
 for r in archive_rows('team',y):
  uid=r['game_id']
  if uid in wanted:teams.setdefault(uid,{})[r['tri_code']]=(int(r['goals']),int(r['shots']))
 for r in archive_rows('player',y):
  uid=r['game_id']
  if uid not in wanted:continue
  side={'Home':'H','Away':'A'}[r['home_away']]
  goalie=r['position_code']=='G'
  prefix='goalie_stats_' if goalie else 'skater_stats_'
  data={'position':r['position_code'],'sweaterNumber':r['jersey_number'],'toi':r[prefix+'time_on_ice']}
  fields={'goals':'goals','assists':'assists','pim':'pim' if goalie else 'penalty_minutes'}
  if goalie:fields.update(shotsAgainst='shots',saves='saves')
  else:fields.update(sog='shots',hits='hits',powerPlayGoals='power_play_goals',blockedShots='blocked',plusMinus='plus_minus',takeaways='takeaways',giveaways='giveaways')
  for key,col in fields.items():data[key]=int(r[prefix+col])
  if goalie:data['goalsAgainst']=data['shotsAgainst']-data['saves']
  else:
   data['points']=data['goals']+data['assists']
   if r[prefix+'faceoff_taken'] and int(r[prefix+'faceoff_taken']):data['faceoffWinningPctg']=round(int(r[prefix+'face_off_wins'])/int(r[prefix+'faceoff_taken']),6)
  groups.setdefault((uid,side),{})[r['player_id']]=(r['player_full_name'],data)
 count=0
 for uid,t in teams.items():
  g,src,h,a,x,v=wanted[uid]
  if set(t)!={h,a} or (t[h][0],t[a][0])!=(x,v):continue
  if c.execute('select 1 from player_stats where game=? limit 1',(g,)).fetchone():continue
  both={(g,s):groups.get((uid,s),{}) for s in 'HA'}
  for s,name in [('H',h),('A',a)]:
   people=both[g,s]
   if len(people)<16 or not any(d['position']=='G' for _,d in people.values()):break
   if sum(d.get('sog',0) for _,d in people.values())!=t[name][1]:break
   if t[name][0]-sum(d['goals'] for _,d in people.values()) not in (0,1):break
  else:
   saveplayers(c,both,16)
   for s,name in [('H',h),('A',a)]:sidesave(c,g,s,{'Goals':t[name][0],'Shots':t[name][1],'Source':'fastRhockey · participating players'})
   count+=1
 return count

dstatus='Ready'
dguard=threading.Lock()
def d1sync(manual=False):
 global dstatus
 from contextlib import closing
 if not dguard.acquire(False):return
 try:
  with closing(sqlite3.connect('atlas.sqlite',timeout=60)) as c:
   tasks=[]
   for year in range(2027,2021,-1):
    for league in college_basket:
     last=c.execute("select issue,julianday('now','localtime')-julianday(checked) from hoops where league=? and year=?",(league,year)).fetchone()
     if last:
      issue,age=last
      if year!=2027 and not issue:continue
      if year!=2027 and not manual and issue and issue.endswith('player totals') and ',' not in issue and Path('repairs.enabled').exists():continue
      if not manual and age is not None and age<(1 if year==2027 or issue.startswith('Retry') else 7):continue
     tasks.append((league,year))
   if not tasks:return
   warnings=0
   for idx,(league,year) in enumerate(tasks,1):
    dstatus=f'Queued · {idx}/{len(tasks)} · waiting for database'
    with lock:
     if pause.is_set() or (not manual and not Path('d1.enabled').exists()):
      dstatus='Paused · resume with Sync D1';return
     if idx==1:
      dstatus='Backing up basketball database'
      with closing(sqlite3.connect('d1-backup.tmp')) as backup:c.backup(backup)
      os.replace('d1-backup.tmp','d1-backup.sqlite')
      if c.execute('pragma journal_mode').fetchone()[0]=='delete':
       c.execute('pragma journal_mode=truncate');c.execute('pragma synchronous=EXTRA')
     dstatus=f"{idx}/{len(tasks)} · D1 {'Men' if league==105 else 'Women'} · {year-1}–{year}"
     try:
      with c:issue=bseason(c,league,year)
     except sqlite3.Error:raise
     except Exception as err:issue='Retry · '+str(err)[:140]
     warnings+=bool(issue)
     with c:c.execute('insert or replace into hoops values(?,?,?,?)',(league,year,datetime.datetime.now().isoformat(timespec='minutes'),issue))
    time.sleep(.3)
   total,incomplete=c.execute("select count(*),sum((select count(distinct side) from player_stats where game=+g.id)<2) from games g where league in (105,106)").fetchone()
   dstatus=f'D1 sync finished · {total:,} games · {incomplete or 0} incomplete · see coverage for source warnings'
   if warnings and sys.platform=='darwin':subprocess.run(['osascript','-e','display notification "'+dstatus+'" with title "Match Atlas"'],check=False)
 except Exception as err:dstatus='D1 stopped · '+str(err)
 finally:dguard.release()
def d1daily():
 while True:
  if Path('d1.enabled').exists():d1sync()
  time.sleep(1800)

from contextlib import closing
import re
feeds={'soccer':('Soccer','soccer/all'),'nba':('NBA','basketball/nba'),'wnba':('WNBA','basketball/wnba'),'men':('D1 Men','basketball/mens-college-basketball'),'women':('D1 Women','basketball/womens-college-basketball'),'nhl':('NHL','hockey/nhl'),'mlb':('MLB','baseball/mlb'),'nfl':('NFL','football/nfl'),'fbs':('FBS','football/college-football'),'fcs':('FCS','football/college-football')}
groups={'men':50,'women':50,'fbs':80,'fcs':81}
live_locks={k:threading.Lock() for k in feeds}
def espn(k,uid='',date=''):
 if uid and not re.fullmatch('[0-9]{5,14}',uid):raise ValueError('Invalid event')
 suffix='/summary?event='+uid if uid else '/scoreboard?limit=500'+('&groups='+str(groups[k]) if k in groups else '')+('&dates='+date if date else '')
 for host in ['site.api.espn.com','site.web.api.espn.com']:
  try:
   url='https://'+host+'/apis/site/v2/sports/'+feeds[k][1]+suffix
   with urllib.request.urlopen(url,timeout=8) as r:b=json.loads(r.read(18000000))
   if uid:
    if str(b['header']['competitions'][0]['id'])!=uid:raise ValueError('Event mismatch')
   elif not isinstance(b['events'],list):raise ValueError('Missing events')
   return b
  except Exception as err:
   if host.startswith('site.web') or getattr(err,'code',0) in (403,429):raise
def scoreboard(k,uid='',date=''):
 key=k+'/'+uid+'/'+date
 with live_locks[k],closing(sqlite3.connect('live.sqlite',timeout=15)) as c:
  c.execute('create table if not exists snapshots(key text primary key,stamp integer,body blob)')
  row=c.execute('select stamp,body from snapshots where key=?',(key,)).fetchone()
  if row and time.time()-row[0]<20:return json.loads(gzip.decompress(row[1])),row[0],''
  try:
   try:data=espn(k,uid,date)
   except Exception:
    if uid or k not in ('nhl','mlb'):raise
    data=league_board(k,date)
   if not uid:data={'official':data.get('official',False),'events':[{f:event.get(f) for f in ('id','name','date','status','competitions')} for event in data['events']]}
   stamp=int(time.time())
   with c:
    c.execute('delete from snapshots where stamp<?',(stamp-172800,))
    c.execute('insert or replace into snapshots values(?,?,?)',(key,stamp,gzip.compress(json.dumps(data).encode(),1)))
   return data,stamp,''
  except Exception as err:
   if row:return json.loads(gzip.decompress(row[1])),row[0],'Cached · '+str(err)
   return {},0,str(err)
def boxlines(b):
 for t in b.get('boxscore',{}).get('players',[]):
  for section in t.get('statistics',[]):
   for a in section.get('athletes',[]):
    if a.get('didNotPlay'):continue
    yield t['team'],section.get('name',''),a,dict(zip(section.get('labels',[]),a.get('stats',[])))
gap_sql="""select g.id,g.league,g.day,g.home,g.away,g.h,g.a,g.source,
(select count(*) from player_stats where game=+g.id and side='H') ph,
(select count(*) from player_stats where game=+g.id and side='A') pa,
(select count(*) from team_stats where game=+g.id and stats!='{}') nt
from games g """
def missing(c,i):
 n=16 if i==107 else 9 if i==108 else 5 if 103<=i<=106 else 11 if i<100 else 1
 return c.execute('select * from ('+gap_sql+'where g.league=?) where ph<? or pa<? or nt<2 order by day desc',(i,n,n)).fetchall()
def mend(c,r):
 g,i,day,h,a,x,y,src,ph,pa,nt=r
 uid=src.split()[-1]
 if i==107 and src.startswith('NHL '):
  row=(g,src,h,a,x,y)
  data=nhlget(row)
  with c:nhlbox(c,row,data)
  return 'NHL box score saved'
 if not src.startswith('SportsDataverse ') or i not in (103,104,105,106):return 'No matching source ID'
 k={103:'nba',104:'wnba',105:'men',106:'women'}[i]
 b=espn(k,uid)
 match=b['header']['competitions'][0]
 if not match['status']['type']['completed']:return 'Awaiting final'
 teams={t['homeAway']:t for t in match['competitors']}
 lines={}
 for t,section,p,stats in boxlines(b):
  athlete=p['athlete']
  if not str(stats.get('PTS')).isdigit() or not athlete.get('id'):continue
  for raw,new in [('FG','FG'),('3PT','3P'),('FT','FT')]:
   parts=str(stats.pop(raw,'')).split('-')
   if len(parts)==2:stats[new+'M'],stats[new+'A']=parts
  stats['Min']=stats.pop('MIN','');stats['Starter']=p.get('starter');stats['Source']='ESPN summary'
  prefix=(basket if i<105 else college_basket)[i][0]
  lines.setdefault(t['id'],{})[prefix+':'+str(athlete['id'])]=(athlete['displayName'],stats)
 valid={}
 for side,where,name,score,old in [('H','home',h,x,ph),('A','away',a,y,pa)]:
  t=teams[where]
  if t['team']['displayName']!=name or int(t['score'])!=score:return 'Team or score mismatch'
  ps=lines.get(t['team']['id'],{})
  if old<5 and len(ps)>=5 and sum(int(z['PTS']) for _,z in ps.values())==score:valid[g,side]=ps
 if not valid:return 'ESPN player totals missing or inconsistent'
 with c:saveplayers(c,valid,5)
 return 'Validated '+str(len(valid))+' team(s)'
repair_status='Ready'
repair_guard=threading.Lock()
def repairs(auto=False):
 global repair_status
 if not repair_guard.acquire(False):return
 try:
  with closing(sqlite3.connect('atlas.sqlite',timeout=30)) as c:
   with lock,c:c.execute('create table if not exists attempts(game integer primary key,checked integer,note text)')
   last=dict(c.execute('select game,checked from attempts'))
   todo=[r for i in (105,106,103,104,107) for r in missing(c,i) if not auto or time.time()-last.get(r[0],0)>604800]
   todo.sort(key=lambda r:(r[1]==107,last.get(r[0],0)))
   for j,r in enumerate(todo[:100]):
    if pause.is_set() or (auto and not Path('repairs.enabled').exists()):break
    repair_status=f'Checking {j+1} / {min(len(todo),100)} · {r[3]} vs {r[4]}'
    with lock:
     try:note=mend(c,r)
     except sqlite3.Error:raise
     except Exception as err:
      if getattr(err,'code',0) in (403,429):raise
      note='Unavailable · '+str(err)[:100]
     with c:c.execute('insert or replace into attempts values(?,?,?)',(r[0],int(time.time()),note))
    time.sleep(.6)
   repair_status='Pass finished · refresh coverage for remaining gaps'
 except Exception as err:repair_status='Repair stopped · '+str(err)
 finally:repair_guard.release()
def repair_daily():
 while True:
  if Path('repairs.enabled').exists():repairs(True)
  time.sleep(3600)

def league_board(k,date):
 def item(day,detail,state,teams):
  return {'id':'','date':day,'competitions':[{'status':{'type':{'state':state,'detail':detail}},'competitors':[{'homeAway':s,'score':score,'team':{'displayName':name}} for s,name,score in teams]}]}
 events=[]
 if k=='nhl':
  dt=datetime.datetime.strptime(date,'%Y%m%d').date().isoformat() if date else 'now'
  data=json.loads(nhlfile('https://api-web.nhle.com/v1/score/'+dt))
  for g in data['games']:
   st=g['gameState']
   state='post' if st in ('OFF','FINAL') else 'in' if st in ('LIVE','CRIT') else 'pre'
   teams=[(s,g[s+'Team']['abbrev'],g[s+'Team'].get('score','')) for s in ('home','away')]
   events.append(item(g['startTimeUTC'],st+' '+str(g.get('period',''))+' '+g.get('clock',{}).get('timeRemaining',''),state,teams))
 else:
  dt=datetime.datetime.strptime(date,'%Y%m%d').date() if date else datetime.date.today()
  with urllib.request.urlopen('https://statsapi.mlb.com/api/v1/schedule?sportId=1&date='+str(dt),timeout=8) as resp:data=json.load(resp)
  for day in data['dates']:
   for g in day['games']:
    st=g['status']
    teams=[(s,g['teams'][s]['team']['name'],g['teams'][s].get('score','')) for s in ('home','away')]
    events.append(item(g['gameDate'],st['detailedState'],{'Live':'in','Final':'post'}.get(st['abstractGameState'],'pre'),teams))
 return {'events':events,'official':True}

# Football-Data.co.uk completed fixtures, season starting years.
benchmarks={0:'E0',1:'E1',2:'E2',3:'E3',4:'EC',7:'SP1',8:'SP2',10:'I1',11:'I2',14:'D1',15:'D2',17:'F1',18:'F2',19:'P1',22:'SC0',23:'SC1',24:'N1',26:'B1',27:'T1',35:'G1'}
audit_guard=threading.Lock()
audit_status='Ready'
def audit_init():
 with closing(sqlite3.connect('atlas.sqlite',timeout=30)) as db:
  db.executescript('''create table if not exists reference_checks(lid integer,season text,checked text,payload text,primary key(lid,season));
  create table if not exists reference_stats(game integer,side text,fields text,primary key(game,side));''')
def get_reference(code,y):
 url=f'https://www.football-data.co.uk/mmz4281/{y%100:02}{(y+1)%100:02}/{code}.csv'
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'MatchAtlas/7.6.1'}),timeout=28) as response:
  raw=response.read(4000000)
 if len(raw)>=4000000:raise ValueError('Oversize file')
 return raw
def reference_rows(raw,code,y):
 try:s=raw.decode('utf-8-sig')
 except UnicodeDecodeError:s=raw.decode('cp1252')
 games={}
 for r in csv.DictReader(io.StringIO(s)):
  if (r.get('Div') or '').strip()!=code:continue
  if not all((r.get(f) or '').isdigit() for f in ['FTHG','FTAG']):continue
  d=datetime.datetime.strptime(r['Date'].strip(),'%d/%m/%Y').date()
  if d>datetime.date.today() or not datetime.date(y,6,1)<=d<=datetime.date(y+1,7,31):continue
  key=(d.isoformat(),r['HomeTeam'].strip(),r['AwayTeam'].strip())
  if not all(key) or key in games:raise ValueError('Invalid or duplicate reference')
  games[key]=(int(r['FTHG']),int(r['FTAG']),r)
 if len(games)<(20 if y==2026 else 100):raise ValueError('Empty or incomplete fixture list')
 return games
def compare_ref(db,lid,y,games,fill=False,restore=False):
 season=f'{y}-{(y+1)%100:02}'
 local={(d,h,a):(x,v,g) for g,d,h,a,x,v in db.execute('select id,day,home,away,h,a from games where league=? and season=?',(lid,season))}
 # Infer aliases only from repeated, unique home/away and result signatures.
 def signatures(data):
  out=defaultdict(list)
  for (d,h,a),(x,v,_) in data.items():out[d,x,v].append((h,a))
  return out
 left=signatures(local);right=signatures(games)
 votes=defaultdict(Counter)
 for sig in left.keys() & right.keys():
  if len(left[sig])==len(right[sig])==1:
   for orig,dest in zip(right[sig][0],left[sig][0]):votes[orig][dest]+=1
 names={t for k in local for t in k[1:]}
 aliases={}
 for name in {t for k in games for t in k[1:]}:
  if name in names:aliases[name]=name
  elif lid in (2,3) and y==2025:
   # Resolve short club names only when a unique team and repeated results agree.
   base={'Bristol Rvs':'Bristol Rovers','Peterboro':'Peterborough'}.get(name,name)
   choices=[t for t in names if t==base or t.startswith(base+' ')]
   if len(choices)==1 and votes[name][choices[0]]>=3:aliases[name]=choices[0]
  elif len(votes[name])==1 and sum(votes[name].values())>=3:aliases[name]=next(iter(votes[name]))
 counts=Counter(aliases.values())
 aliases={a:b for a,b in aliases.items() if counts[b]==1}
 inserted=0
 if restore and y<2026:
  # Never add a date-shifted match, a second match for one club that day or an unresolved club.
  dates={row[0] for row in db.execute("select day from games where league=? and season!=?",(lid,season))}
  if not local and not any(d in dates for d,h,a in games):
   aliases={n:n for d,h,a in games for n in (h,a)}
  pair_history=defaultdict(set)
  for (d,h,a),(x,v,_) in local.items():pair_history[h,a].add((d,x,v))
  reference_history=defaultdict(set)
  for (d,h,a),(x,v,_) in games.items():
   if h in aliases and a in aliases:reference_history[aliases[h],aliases[a]].add((d,x,v))
  occupied={(d,n) for d,h,a in local for n in (h,a)}
  for (d,h,a),(x,v,r) in games.items():
   if h not in aliases or a not in aliases:continue
   h,a=aliases[h],aliases[a]
   if h==a or d in dates or (d,h,a) in local or (d,h) in occupied or (d,a) in occupied:continue
   if pair_history[h,a]:
    if lid not in (22,23,26,35):continue
    if not pair_history[h,a].issubset(reference_history[h,a]):continue
    if len(pair_history[h,a])>=len(reference_history[h,a]):continue
   if any(n.startswith(('=','+','-','@')) for n in (h,a)):continue
   if names and not names.issubset(set(aliases.values())):continue
   g=addgame(db,lid,season,d,h,a,x,v,'Football-Data.co.uk '+benchmarks[lid])
   local[d,h,a]=(x,v,g);pair_history[h,a].add((d,x,v));occupied.update(((d,h),(d,a)));inserted+=1
 used=set();issues=[];added=0;matched=0
 for (date,home,away),(x,v,r) in games.items():
  key=(date,aliases.get(home),aliases.get(away))
  if None in key[1:]:why='Unresolved club name'
  elif key not in local:why='No matching fixture or date'
  elif local[key][:2]!=(x,v):why='Score conflict'
  else:
   used.add(key);matched+=1
   if fill:
    g=local[key][2]
    for side in 'HA':
     row=db.execute('select stats from team_stats where game=? and side=?',(g,side)).fetchone()
     stats=json.loads(row[0]) if row else {}
     patch={}
     for f,label in [('S','Shots'),('ST','On target'),('F','Fouls'),('C','Corners'),('Y','Yellow'),('R','Red'),('xG','xG')]:
      val=r.get(side+f) or ''
      if re.fullmatch(r'[0-9]+(?:\.[0-9]+)?',val) and label not in stats:patch[label]=val
     if patch:
      sidesave(db,g,side,patch)
      old=db.execute('select fields from reference_stats where game=? and side=?',(g,side)).fetchone()
      db.execute('insert or replace into reference_stats values(?,?,?)',(g,side,json.dumps(sorted(set(patch)|set(json.loads(old[0]) if old else [])))))
      added+=1
   continue
  issues.append([date,home,away,x,v,why])
 for key in sorted(local.keys()-used):
  issues.append([*key,*local[key][:2],'Local only / unmatched'])
 return dict(inserted=inserted,total=len(games),matched=matched,latest=max(k[0] for k in games),issues=issues,added=added)
def audit_files(db,i):
 records={y:(dt,json.loads(data)) for y,dt,data in db.execute('select season,checked,payload from reference_checks where lid=?',(i,))}
 if i in benchmarks:
  for yr in range(2021,2027):
   season=f'{yr}-{(yr+1)%100:02}'
   file=Path('coverage-reports')/f'{i}-{season}.json'
   try:
    data=json.loads(file.read_text(encoding='utf8'))
    records[season]=(data['checked'],data['result'])
   except FileNotFoundError:pass
   except (ValueError,KeyError,TypeError,OSError) as err:records[season]=('',{'error':'Report unavailable · '+str(err)})
 return records

def audit_save(path,data):
 tmp=path.with_suffix(path.suffix+'.tmp')
 with tmp.open('wb') as f:
  f.write(data);f.flush();os.fsync(f.fileno())
 os.replace(tmp,path)

def referee(lid,fill=False,restore=False):
 global audit_status
 if not audit_guard.acquire(False):return
 import traceback
 step='Read saved comparisons'
 added=errors=inserted=finished=0
 try:
  ids=list(benchmarks) if lid=='all' else [int(lid)]
  uri='file:atlas.sqlite?mode=ro'
  with closing(sqlite3.connect(uri,uri=True,timeout=30)) as c:
   records={i:audit_files(c,i) for i in ids}
  jobs=[(i,y,f'{y}-{(y+1)%100:02}') for y in range(2026,2020,-1) for i in ids if i in benchmarks]
  if not fill:jobs.sort(key=lambda x:'total' in records[x[0]].get(x[2],('',{}))[1])
  step='Create report folder'
  folder=Path('coverage-reports')
  folder.mkdir(exist_ok=True)
  if fill:
   step=audit_status='Verify pre-repair backup'
   with lock,closing(sqlite3.connect(uri,uri=True,timeout=30)) as db:
    with closing(sqlite3.connect('soccer-audit.tmp')) as backup:
     db.backup(backup)
     if backup.execute('pragma quick_check').fetchone()!=('ok',):raise ValueError('Backup failed integrity check')
    os.replace('soccer-audit.tmp','soccer-audit.sqlite' if Path('before-soccer-repair.sqlite').exists() else 'before-soccer-repair.sqlite')
  for j,(i,y,season) in enumerate(jobs,1):
   if pause.is_set():audit_status='Paused for update · run again to resume';return
   code=benchmarks[i];tag=f'{code} · {season}'
   audit_status=f'{j}/{len(jobs)} · {tag} · {added} team records enriched'
   step='Read fixture cache · '+tag
   path=Path(f'fixtures-{code}-{y}.csv')
   games=None
   if path.exists() and (y<2026 or time.time()-path.stat().st_mtime<3600):
    try:games=reference_rows(path.read_bytes(),code,y)
    except (ValueError,UnicodeError,KeyError,csv.Error):pass
   if games is None:
    step='Download · '+tag
    try:
     raw=get_reference(code,y)
     games=reference_rows(raw,code,y)
    except Exception as err:
     errors+=1
     if getattr(err,'code',0) in (403,429):raise
     step='Save source error · '+tag
     result={'error':str(err)[:140]}
    else:
     step='Save fixture cache · '+tag
     audit_save(path,raw)
   if games is not None:
    step='Open database · '+tag
    with lock,closing(sqlite3.connect('file:atlas.sqlite?mode=rw' if fill else uri,uri=True,timeout=60)) as db:
     if fill and db.execute('pragma journal_mode').fetchone()[0]=='delete':
      step='Set repair journal · '+tag
      db.execute('pragma journal_mode=truncate')
      db.execute('pragma synchronous=EXTRA')
     with db:
      step=('Repair' if fill else 'Compare')+' · '+tag
      result=compare_ref(db,i,y,games,fill,restore)
      step='Commit · '+tag
    added+=result['added'];inserted+=result['inserted']
   step='Save report · '+tag
   audit_save(folder/f'{i}-{season}.json',json.dumps({'checked':datetime.datetime.now().isoformat(timespec='minutes'),'result':result}).encode())
   finished+=1
  audit_status=f'Finished · {finished-errors}/{len(jobs)} compared · {errors} unavailable · {inserted} games added · {added} team records enriched'
 except Exception as err:
  audit_status=f'Stopped · {step} · {finished} reports saved this run · {getattr(err,"sqlite_errorname",type(err).__name__)} · {err}'
  try:
   with open('sync-errors.log','a') as out:
    print(datetime.datetime.now(),audit_status,'SQLite',sqlite3.sqlite_version,'code',getattr(err,'sqlite_errorcode','unknown'),file=out)
    traceback.print_exc(file=out)
  except OSError:pass
 finally:audit_guard.release()
