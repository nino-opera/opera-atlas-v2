"""Mirror unchanged, verified catalogue images from the original archive and Commons."""
import json, re, time, requests
from pathlib import Path
from io import BytesIO
from PIL import Image

root=Path('archive')
root.mkdir(exist_ok=True)
manifest=root/'sources.json'
items=json.loads(manifest.read_text()) if manifest.exists() else {}
old='https://raw.githubusercontent.com/nino-opera/opera-atlas/main/'
commons='https://upload.wikimedia.org/wikipedia/commons/'
headers={'User-Agent':'OperaAtlas/2 (https://github.com/nino-opera/opera-atlas-v2)'}
def save(src,slug,preview=None):
 if src in items and Path(items[src]).exists():return
 assert re.fullmatch('[a-z0-9-]+',slug)
 if src.startswith('images/'):
  assert re.fullmatch('images/[a-zA-Z0-9_./-]+',src) and '..' not in src
  candidates=[old+src]
 elif src.startswith(commons):
  candidates=[preview,src] if preview else [src]
  if '/thumb/' in src:candidates.append(src.replace('/thumb/','/').rsplit('/',1)[0])
 else:return
 for url in candidates:
  try:
   with requests.get(url,timeout=14,stream=True,allow_redirects=False,headers=headers) as r:
    if r.status_code!=200:
     print('REMOTE',slug,r.status_code)
     if r.status_code==429:break
     continue
    data=bytearray()
    for part in r.iter_content(65536):
     data.extend(part)
     if len(data)>12000000:raise ValueError('size')
   im=Image.open(BytesIO(data))
   assert im.format in ('JPEG','PNG','WEBP') and min(im.size)>=100 and im.width*im.height<50000000
   im.verify()
   path=root/(slug+'.'+{'JPEG':'jpg','PNG':'png','WEBP':'webp'}[im.format])
   path.write_bytes(data)
   items[src]=str(path)
   print('PHOTO',slug,im.size,len(data))
   break
  except Exception as e:print('SKIP',slug,str(e)[:90])
  finally:time.sleep(2 if 'wikimedia.org/' in url else .12)
n=json.load(open('data.json'))['nino']
save(n['img'],'nino-surguladze')
for i,x in enumerate(n['gallery']):save(x['src'],'nino-'+str(i+1))
for i,x in enumerate(n['rev']['cards']):save(x['img'],'review-'+str(i+1))
for a in json.load(open('singers.json'))['singers']:
 im=a.get('img') or {}
 if im.get('lic','').startswith(('CC BY','Public domain')):save(im['src'],a['id'])
paths=re.findall(r"\{path:'([^']+)',author:",Path('app.js').read_text())
missing=[path.split('/')[-1] for path in paths if commons+path not in items]
previews={}
if missing:
 response=requests.get('https://commons.wikimedia.org/w/api.php',params=dict(action='query',titles='|'.join('File:'+name for name in missing),prop='imageinfo',iiprop='url',iiurlwidth=1280,format='json'),headers=headers,timeout=30)
 response.raise_for_status()
 for page in response.json()['query']['pages'].values():
  if 'imageinfo' not in page:continue
  info=page['imageinfo'][0]
  candidate=info.get('thumburl','')
  if candidate.startswith(('https://thumb.wikimedia.org/','https://upload.wikimedia.org/')):
   previews[page['title'][5:].replace(' ','_')]=candidate
for i,path in enumerate(paths):
 save(commons+path,'tbilisi-'+str(i+1),previews.get(path.split('/')[-1]))
manifest.write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n')
print('COUNT',len(items))

# Report free portrait candidates for editorial review before adding photos.
names=[a['name']['en'] for a in json.load(open('singers.json'))['singers'] if not a.get('img')]
if names:
 for lang in ['en','de','it','fr','es','ru']:
  response=requests.get('https://'+lang+'.wikipedia.org/w/api.php',params=dict(action='query',titles='|'.join(names),prop='pageimages|pageprops',piprop='name',pilicense='free',pilimit=50,ppprop='wikibase_item',redirects=1,format='json'),headers=headers,timeout=25)
  print('WIKI',lang,response.status_code)
  if not response.ok:continue
  for page in response.json()['query']['pages'].values():
   if 'pageimage' in page:print('CANDIDATE',json.dumps([page['title'],page.get('pageprops',{}).get('wikibase_item'),page['pageimage']],ensure_ascii=False))
  time.sleep(1)
