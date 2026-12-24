"""Offline checks of the deployable catalogue."""
import json,re
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree as ET
def load(name):return json.loads(Path(name).read_text(encoding='utf8'))
def check(node):
 global translated
 if isinstance(node,list):
  for child in node:check(child)
 if isinstance(node,dict):
  if set(node)&{'ka','en','it'}:
   assert all(isinstance(node.get(k),str) and node[k].strip() for k in ('ka','en','it')),node
   assert not re.search('[ა-ჰ]',node['en']+node['it']),node
   translated+=1
  for child in node.values():check(child)
translated=0
for name in ['data.json','singers.json']:check(load(name))
print('Trilingual fields',translated)
artists=load('singers.json')['singers']
assert len({a['id'] for a in artists})==len(artists)
guides=[a['guide'] for a in artists if 'guide' in a]
assert {g['number'] for g in guides}==set(range(1,46))
assert all(urlparse(g['source']).scheme=='https' and g['opera'] and g['search'] for g in guides)
print('Singers',len(artists),'listening guides',len(guides))
urls=[node.text for node in ET.parse('sitemap.xml').iter() if node.tag.endswith('}loc')]
assert urls==Path('sitemap.txt').read_text().splitlines()
assert len(set(urls))==len(urls)
for url in urls:
 page=Path(url.split('/')[-1] or 'index.html').read_text()
 assert 'rel="canonical" href="'+url+'"' in page and 'noindex' not in page
 assert json.loads(re.search(r'application/ld\+json">(.*?)</script>',page)[1])['url']==url
 for link in re.findall(r'href="([a-z0-9-]+\.html)"',page):assert Path(link).is_file()
print('Sitemap pages',len(urls))
events=load('programme.json')['events']
for row in events:
 if row.get('ticket'):
  dest=urlparse(row['ticket'])
  assert dest.scheme=='https' and dest.hostname in {'tkt.ge','www.tkt.ge','biletebi.ge','www.biletebi.ge','tickets.teatroreal.es','teatroregiotorino.vivaticket.it','opera.org.au'}
print('Listings',len(events),'with ticket links',sum(bool(x.get('ticket')) for x in events))

photos=json.loads(re.search(r'id="archive-data" type="application/json">(.*?)</script>',Path('photo-chronology.html').read_text(),re.S)[1])
assert len(photos)==30 and len({g['id'] for g in photos})==30
assert sum('img' in i for g in photos for i in g['items'])==25
assert sum('img' not in i for g in photos for i in g['items'])==41
assert any(g['year'] is None and g['id']=='undated-portraits' for g in photos)
productions={p['id'] for p in load('productions.json')}
for g in photos:
 assert not g.get('production') or g['production'] in productions
 assert len(g['title'])==3 and all(g['title'])
 for item in g['items']:
  assert len(item['label'])==3 and all(item['label'])
  if 'img' in item:assert Path(item['img']).is_file(),item['img']
  if 'url' in item:assert urlparse(item['url']).scheme=='https'
  if 'license' in item:assert 'url' in item and item['credit']
print('Photo chronology',len(photos),'groups, 25 images and 41 source links')

# All catalogue references resolve to stable artist profiles.
creative=load('creative-people.json')
linked={p['id'] for kind in ('conductors','directors') for p in creative[kind]}
assert len(creative['conductors'])==34 and len(creative['directors'])==21
assert len(linked)==55
projects=load('productions.json')
assert len(projects)==40
assert all(person['id'] in linked for p in projects for person in [p['director'],p['conductor']] if person and person['id'])
assert len({person['id'] for p in projects for person in [p['director'],p['conductor']] if person and person['id']})==36
for kind in ('conductors','directors'):
 page=Path(kind+'.html').read_text()
 for person in creative[kind]:
  assert 'id="'+person['id']+'"' in page
  if person.get('photo',{}).get('local'):assert Path(person['photo']['src']).is_file()
awards=Path('honours.html').read_text()
assert awards.count('<article class="award"')==7 and 'honours.html' in Path('nino-surguladze.html').read_text()
print('Honours chronology and expanded creative links OK')
