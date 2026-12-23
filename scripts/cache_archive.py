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

# Portraits selected from article lead images. Only cache freely licensed copies.
import html
from PIL import ImageOps
portraits={
 "ailyn pérez": "Ailyn_Perez1.jpg",
 "angela gheorghiu": "Angela_Gheorghiu_as_Floria_Tosca_at_San_Francisco_Opera,_November_2012.jpg",
 "anna netrebko": "Anna_Netrebko_-_Romy_2013_a.jpg",
 "asmik grigorian": "Asmik_Grigorian_by_Augustas_Didzgalvis.jpg",
 "benjamin bernheim": "Benjamin_Bernheim_in_Paris.jpg",
 "birgit nilsson": "Birgit-Nilsson-standing-and-singing-on-the-stage-391837722733.jpg",
 "bryn terfel": "Bryn_Terfel_in_Stockholm_2013-22.jpg",
 "cesare siepi": "Cesare_Siepi,_anni_1950_-_collezione_Tino_Barindelli.tif",
 "christa ludwig": "KS_Christa_Ludwig,_geboren_am_16._März_1928_in_Berlin,_deutsche_Opern-_und_Konzertsängerin_(Mezzosopran)_wurde_zur_Ehrenpräsidentin_der_Hilde_Zadek_Stiftung_ernannt._(17122239712)_(cropped).jpg",
 "diana damrau": "Diana_Damra,_Sopran_(17162764382)_(cropped).jpg",
 "dietrich fischer-dieskau": "Dietrich_Fischer-Dieskau_-_Buste,_face_-_Baryton_allemand_-_btv1b10219465v.jpg",
 "edita gruberová": "2013_Edita_Gruberová_(8728833715).jpg",
 "elena obraztsova": "Elena_Obraztsova_cropped.jpg",
 "elīna garanča": "Elina_Garanca_(cropped).jpg",
 "ettore bastianini": "Ettore_Bastianini,_anni_1950_-_collezione_Tino_Barindelli.tif",
 "fiorenza cossotto": "Fiorenza_Cossotto_Aida_April_1963.jpg",
 "javier camarena": "RECITALES_1_(cropped).JPG",
 "jonas kaufmann": "Jonas_Kaufmann_9_May_2008_London.jpg",
 "jonathan tetelman": "Jonathan_Tetelman.jpg",
 "joyce didonato": "Joyce_DiDonato_Wigmore_Hall.jpg",
 "juan diego flórez": "Florez_Juan_Diego-4300_(16960810518)_(2)_(cropped).jpg",
 "jussi björling": "Jussi_Björling_1953.jpg",
 "leontyne price": "Leontyne_Price_(color)_by_Jack_Mitchell.jpg",
 "lise davidsen": "Lise_Davidsen_promotional_video_for_Deutsche_Oper_Berlin.png",
 "lisette oropesa": "Lisette-oropesa-park-avenue-armory.jpg",
 "ludovic tézier": "Ludovic_Tézier,_Opéra-Bastille,_Don_Carlo,_Posa_2010.jpg",
 "marilyn horne": "Marilyn_Horne_1972_PBS_publicity.jpg",
 "piotr beczała": "Piotr_Beczała.png",
 "plácido domingo": "Concierto_de_Plácido_Domingo_(cropped).jpg",
 "renata tebaldi": "Renata_Tebaldi_1974.jpg",
 "rené pape": "RPape-2016.jpg",
 "roberto alagna": "ALAGNA-24x30-2004b.jpg",
 "sondra radvanovsky": "Sondra_Radvanovsky_portrait.jpg",
 "mario del monaco": "S.Kragujevic,_Mario_Del_Monako.JPG",
 "leyla gencer": "Leyla_Gencer_67.jpg"
}
credits=root/'portraits.json'
catalog=json.loads(credits.read_text()) if credits.exists() else {}
byfile={portraits[a['name']['en'].lower()].replace('_',' '):a['id'] for a in json.load(open('singers.json'))['singers'] if a['name']['en'].lower() in portraits and a['id'] not in catalog}
def clean(meta,key):
 return ' '.join(html.unescape(re.sub('<[^>]*>',' ',meta.get(key,{}).get('value',''))).split())
for offset in range(0,len(byfile),8):
 batch=list(byfile)[offset:offset+8]
 response=requests.get('https://commons.wikimedia.org/w/api.php',params=dict(action='query',titles='|'.join('File:'+name for name in batch),prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=500,format='json'),headers=headers,timeout=35)
 print('COMMONS',response.status_code)
 if not response.ok:continue
 for page in response.json()['query']['pages'].values():
  name=page['title'][5:]
  slug=byfile.get(name)
  if not slug or not page.get('imageinfo'):
   print('MISSING',name);continue
  info=page['imageinfo'][0]
  meta=info['extmetadata']
  lic=clean(meta,'LicenseShortName')
  artist=clean(meta,'Artist')
  if not artist and lic=='Public domain':artist='Unknown · Bibliothèque nationale de France'
  src=info['url']
  print('META',slug,lic,artist[:65],src)
  if not lic.startswith(('CC BY','CC0','Public domain','PDM')) or not artist:continue
  if not re.fullmatch('[a-z-]+',slug):continue
  for u in [info.get('thumburl',''),src]:
   if not u.startswith(commons):continue
   try:
    time.sleep(1.5)
    res=requests.get(u,headers=headers,allow_redirects=False,timeout=24)
    if not res.ok:
     print('HTTP',slug,res.status_code)
     if res.status_code==429:time.sleep(6)
     continue
    im=Image.open(BytesIO(res.content))
    assert min(im.size)>90 and im.width*im.height<58000000
    im=ImageOps.exif_transpose(im).convert('RGB')
    im.thumbnail((600,800))
    path=root/(slug+'.jpg')
    im.save(path,quality=87,optimize=True)
    items[src]=str(path)
    catalog[slug]=dict(src=src,author=artist,lic=lic,lic_u=clean(meta,'LicenseUrl'),file=info['descriptionurl'],w=im.width,h=im.height)
    print('STORED',slug,im.size)
    break
   except Exception as exc:print('PORTRAIT ERROR',slug,str(exc)[:90])
if catalog:
 credits.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n')
 manifest.write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n')
for query in ['"Quinn Kelsey"','"Leyla Gencer"']:
 res=requests.get('https://commons.wikimedia.org/w/api.php',params=dict(action='query',list='search',srsearch=query,srnamespace=6,srlimit=40,format='json'),headers=headers,timeout=30)
 if res.ok:print('RESULT',query,[v['title'] for v in res.json()['query']['search']])
