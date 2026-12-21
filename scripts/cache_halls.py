"""Cache unchanged Wikimedia thumbnails and source credits for selected photographs."""
import json, requests, bs4, time
from pathlib import Path
from urllib.parse import quote
from sources import headers
root=Path('halls')
root.mkdir(exist_ok=True)
names=json.load(open('scripts/halls.json'))
result={}
r=requests.get('https://commons.wikimedia.org/w/api.php',params=dict(action='query',titles='|'.join('File:'+n for a in names.values() for n in a),prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=960,format='json'),headers=headers,timeout=40)
pages={p['title'][5:].replace(' ','_'):p for p in r.json()['query']['pages'].values()}
for k,files in names.items():
 result[k]=[]
 for i,name in enumerate(files):
  try:
   info=pages[name]['imageinfo'][0]
   def field(key):
    return bs4.BeautifulSoup(info['extmetadata'].get(key,{}).get('value',''),'html.parser').get_text(' ',strip=True)
   author,lic=field('Artist'),field('LicenseShortName')
   assert author and (lic=='Public domain' or lic.startswith('CC BY'))
   item=dict(author=author,license=lic,terms=field('LicenseUrl'),source=info['descriptionurl'],full=info['url'],preview=info['thumburl'])
   print('HALL',k,i,author,lic,field('ImageDescription')[:70],flush=True)
   for u in dict.fromkeys([info['thumburl'],info['url']]):
    if not u.startswith(("https://upload.wikimedia.org/","https://thumb.wikimedia.org/")):continue
    res=requests.get(u,headers=headers,timeout=22)
    if res.status_code==429:break
    if res.ok and res.content[:3]==b'\xff\xd8\xff' and len(res.content)<40000000:
     file=root/f'{k}-{i}.jpg'
     file.write_bytes(res.content)
     item['file']=str(file)
     break
   if 'file' not in item:print('Remote preview',name)
   result[k].append(item)
   time.sleep(0.6)
  except Exception as e: print('Skipped',name,str(e)[:110])
assert all(result.values())
assert sum(map(len,result.values()))==sum(map(len,names.values()))
(root/'credits.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
