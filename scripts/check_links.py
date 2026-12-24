"""Check the built site and a bounded daily selection of public catalogue links."""
from collections import defaultdict,Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit,unquote
import json,os,re,time,hashlib
import requests
from PIL import Image

root=Path.cwd()
problems=[]
local=set()
outgoing=defaultdict(set)
def data(path):return json.loads(Path(path).read_text())
def add(url,category):
 if not url:return
 parsed=urlsplit(url)
 if not parsed.scheme and not parsed.netloc:
  path=(root/unquote(parsed.path)).resolve()
  if path==root or not parsed.path:return
  if path.is_relative_to(root) and path.is_dir():path=path/'index.html'
  local.add(path)
  if not path.is_relative_to(root) or not path.is_file():problems.append(('missing',url))
 elif parsed.scheme=='https':outgoing[url].add(category)
 else:problems.append(('invalid',url))

class Links(HTMLParser):
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag in ('a','link'):add(a.get('href'),'reference')
  if tag in ('script','img'):add(a.get('src'),'asset')
  if a.get('property')=='og:image':
   add(a.get('content','').removeprefix('https://nino-opera.github.io/opera-atlas-v2/'),'preview')

for page in Path('.').glob('*.html'):Links().feed(page.read_text())
for asset in ['globe/archive.html','globe/places.js','globe/performances.json']:add(asset,'asset')
for icon in data('manifest.webmanifest')['icons']:add(icon['src'],'asset')
for item in data('archive/sources.json').values():add(item,'asset')
for key,items in data('halls/credits.json').items():
 for item in items:add(item['file'],'asset')
for row in data('singers.json')['singers']:
 src=(row.get('img') or {}).get('src','')
 if src.startswith('https://dspace.nplg.gov.ge/'):add(src,'portrait')
for person in data('partners.json'):
 photo=person.get('photo') or {}
 if photo.get('src'):add(photo['src'],'portrait')
 else:problems.append(('missing portrait',person['id']))
 add(photo.get('file'),'portrait source')
for group in data('creative-people.json').values():
 if isinstance(group,list):
  for person in group:
   if isinstance(person,dict):add((person.get('photo') or {}).get('src'),'portrait')
for path in local:
 if path.suffix in ('.jpg','.jpeg','.png','.webp') and path.is_file() and path.is_relative_to(root):
  try:
   with Image.open(path) as im:im.load()
  except Exception:problems.append(('unreadable',str(path)))
app=Path('app.js').read_text()
for target in json.loads(re.search('const tours=(.*);',app)[1]).values():add(target,'tour')
for target in re.findall("'(https://[^']+)'",app.split('const boxOffices={')[1].split('};')[0]):add(target,'box office')
feed=data('programme.json')
for target in feed['links'].values():add(target,'programme')
for row in feed['events']:
 if row['e']>=date.today().isoformat():
  add(row['u'],'event')
  add(row.get('ticket'),'ticket')

# Only public HTTPS endpoints of known publishers. Never follow arbitrary redirects.
allowed=set('www.youtube.com artsandculture.google.com opera.org.au operawire.com teatroregiotorino.vivaticket.it tickets.teatroreal.es tkt.ge www.tkt.ge biletebi.ge www.biletebi.ge www.carnegiehall.org www.eno.org www.opera.ge www.operadeparis.fr www.operaliege.be www.rbo.org.uk www.staatstheater-regensburg.de www.teatroallascala.org www.teatroreal.es www.teatroregio.torino.it www.wiener-staatsoper.at www.metopera.org tickets.staatstheater-regensburg.de dspace.nplg.gov.ge upload.wikimedia.org raw.githubusercontent.com'.split())
by_host=defaultdict(list)
for url,cats in outgoing.items():
 host=urlsplit(url).netloc
 if host not in allowed:continue
 if cats=={'event'} and int(hashlib.sha256(url.encode()).hexdigest()[:8],16)%14!=date.today().toordinal()%14:continue
 if cats=={'reference'}:continue
 by_host[host].append(url)

def check(urls):
 rows=[]
 for u in urls:
  time.sleep(.45)
  label='review'
  try:
   with requests.get(u,headers={'User-Agent':'OperaAtlas link check (https://github.com/nino-opera/opera-atlas-v2)'},stream=True,timeout=(5,10),allow_redirects=False) as res:
    code=res.status_code
    if code in (404,410):label='missing'
    elif 300<=code<400:label='redirect'
    elif 200<=code<300 and (not outgoing[u].intersection({'asset','portrait'}) or res.headers.get('Content-Type','').startswith('image/')):label='ok'
    elif code in (401,403,429):label='restricted'
  except requests.RequestException:code='network'
  rows.append((label,str(code),u))
  if code in (403,429):break
 return rows
with ThreadPoolExecutor(5) as pool:rows=[r for group in pool.map(check,by_host.values()) for r in group]
stats=Counter(x[0] for x in rows)
stats['skipped_after_limit']=sum(map(len,by_host.values()))-len(rows)
for label,code,u in rows:
 if 'portrait' in outgoing[u]:print('PORTRAIT',label,code,u)
print('LOCAL',len(local),'ERRORS',len(problems),'EXTERNAL',len(rows),dict(stats))
with open(os.environ.get('GITHUB_STEP_SUMMARY','summary.md'),'a') as report:
 print('## Opera Atlas link report',len(local),'local paths,',len(rows),'external checks',dict(stats),sep='\n\n',file=report)
 for label,code,u in rows:
  if label!='ok':
   print(label,code,u)
   print('-',label,code,u.replace(' ','%20'),file=report)
 for kind,u in problems:
  print('LOCAL ISSUE',kind,u)
  print('-',kind,u,file=report)
if problems or stats['missing']:raise SystemExit('Missing or unreadable targets. Inspect the job summary.')
