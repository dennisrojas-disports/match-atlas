from pathlib import Path
import hashlib,html,json,shutil,sqlite3,threading,urllib.request,datetime,time,os,re
from urllib.error import HTTPError
import monitor
base='https://raw.githubusercontent.com/dennisrojas-disports/match-atlas/main/'
version=Path('app/version.txt').read_text().strip()
allowed={'atlas.py','monitor.py','sources.json','update.py'}
guard=threading.Lock()
def log(text):
 with open('history.txt','a') as out:out.write(datetime.datetime.now().isoformat(timespec='minutes')+' · '+text.replace('\n',' ')[:450]+'\n')
def download(name):
 with urllib.request.urlopen(base+name,timeout=18) as r:
  if not r.url.startswith(base):raise ValueError('Unexpected redirect')
  b=r.read(2000001)
  if len(b)>2000000:raise ValueError('File too large')
  return b
def num(s):
 if not re.fullmatch(r'\d+\.\d+\.\d+',s):raise ValueError('Invalid version')
 return tuple(map(int,s.split('.')))
def backup():
 with sqlite3.connect('atlas.sqlite') as a,sqlite3.connect('backup.tmp') as b:a.backup(b)
 os.replace('backup.tmp','manual-backup.sqlite')
def stage():
 if Path('pending').exists() or Path('rollback').exists():raise ValueError('Restart to finish the queued change first')
 folder=Path('LocalPatch')
 local=folder.is_dir()
 def read(name):return (folder/name).read_bytes() if local else download(name)
 raw=read('release.json')
 if local and hashlib.sha256(raw).hexdigest()!=Path('local.sha256').read_text().strip():raise ValueError('Local manifest checksum mismatch')
 m=json.loads(raw);v=m['version']
 if num(v)<=num(version):return 'No newer release found'
 chain=[]
 while True:
  target=m['version'];start=m['from'];files=m['files']
  if not files or set(files)-allowed:raise ValueError('Unsupported update file')
  if not num(version)<num(target) or num(start)>=num(target):raise ValueError('Invalid release chain')
  chain.append((target,files))
  if start==version:break
  if version in m.get('compatible',[]) and {'atlas.py','monitor.py','update.py'}<=set(files):break
  if local or len(chain)>=24 or num(start)<=num(version):raise ValueError('Installed '+version+' · patch requires '+start)
  m=json.loads(read('releases/'+start+'/release.json'))
  if m['version']!=start:raise ValueError('Incorrect intermediate version')
 tmp=Path('staging')
 if tmp.exists():shutil.rmtree(tmp)
 shutil.copytree('app',tmp,ignore=shutil.ignore_patterns('__pycache__'))
 for target,files in reversed(chain):
  for f,digest in files.items():
   b=read('releases/'+target+'/'+f)
   if hashlib.sha256(b).hexdigest()!=digest:raise ValueError('Checksum mismatch '+f)
   if f.endswith('.py'):compile(b,f,'exec')
   else:json.loads(b)
   (tmp/f).write_bytes(b)
 (tmp/'version.txt').write_text(v)
 backup();tmp.rename('pending')
 return 'Verified '+v+' · Restart to apply · '+m.get('notes','')
restart=None
def task(action):
 if not guard.acquire(False):return
 monitor.pause.set()
 try:
  with monitor.lock:
   if action=='manual':Path('instant.enabled').unlink(missing_ok=True);log('Automatic restarts disabled')
   elif action=='backup':backup();log('Saved manual-backup.sqlite')
   elif action=='rollback':
    if not Path('previous').exists() or Path('pending').exists():raise ValueError('No available rollback')
    Path('auto.enabled').unlink(missing_ok=True);Path('rollback').touch();log('Restart to roll back software')
   elif action=='off':Path('auto.enabled').unlink(missing_ok=True);log('Software checks disabled')
   else:
    if action in ('instant','auto'):Path('auto.enabled').touch()
    if Path('LocalPatch').exists() and action!='local':raise ValueError('Move LocalPatch out before online checks')
    if action=='local' and not Path('LocalPatch').exists():raise ValueError('LocalPatch folder missing')
    if action=='instant':Path('instant.enabled').touch()
    if action=='check' and Path('pending').exists():log('Applying staged update')
    else:log(stage())
    if Path('pending').exists() and restart and (action=='check' or (action in ('scheduled','instant') and Path('instant.enabled').exists())):
     restart()
 except HTTPError as err:log('Release channel unavailable · HTTP '+str(err.code)+' · No software changed')
 except Exception as err:log('Update stopped · '+str(err))
 finally:monitor.pause.clear();guard.release()
def daily():
 while True:
  if Path('auto.enabled').exists() and not Path('pending').exists():task('scheduled')
  time.sleep(86400)
def page():
 def button(v,t):return '<button name=action value="'+v+'">'+t+'</button>'
 hist=Path('history.txt')
 h='<h2>Update center · '+html.escape(version)+'</h2><p>Software source · dennisrojas-disports/match-atlas on GitHub. Check and install restarts Atlas after active writes finish. Daily checks stage updates for the next launch unless automatic restarts are enabled.</p>'
 h+='<form method=post action="/software"><input type=hidden name=token value="'+monitor.token+'">'+button('check','Check and install')+(button('manual','Disable automatic restarts') if Path('instant.enabled').exists() else button('instant','Enable daily checks and automatic restarts'))+(button('off','Disable automatic checks') if Path('auto.enabled').exists() else button('auto','Enable daily software checks'))+button('backup','Back up database')+button('local','Verify local patch')
 if Path('previous').exists():h+=button('rollback','Roll back software')
 h+='</form><a href="/?updates=1">Refresh status</a><p>Data sync · '+('Daily while open' if Path('daily.enabled').exists() else 'Manual')+' · '+html.escape(monitor.message)+'</p>'
 if guard.locked():h+='<p>Waiting for sync or installing. This page reconnects automatically.</p><script>setInterval(async()=>{try{let r=await fetch(location.href,{cache:"no-store"});if(r.ok&&!(await r.text()).includes("Waiting for sync"))location.reload()}catch{}},2000)</script>'
 if Path('pending').exists() or Path('rollback').exists():h+='<p>Restart required for queued changes.</p>'
 h+='<h3>History</h3>'
 return h+(''.join('<p>'+html.escape(l)+'</p>' for l in hist.read_text().splitlines()[-30:][::-1]) if hist.exists() else 'No checks yet.')
