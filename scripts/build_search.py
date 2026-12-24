"""Run python3 scripts/build_search.py from the repository root after catalogue changes."""
import json, re, html, sys
programme_only = "--programme-only" in sys.argv
from pathlib import Path
from xml.etree import ElementTree as ET
from urllib.parse import urljoin

root='https://nino-opera.github.io/opera-atlas-v2/'
read=lambda p:Path(p).read_text(encoding='utf8')
data=json.loads(read('data.json'))
artists=json.loads(read('singers.json'))['singers']
houses=data['houses']
history=json.loads(re.search(r'^const venueHistory=(.*);$',read('app.js'),re.M)[1])
e=html.escape
labels={'home':'ოპერის მსოფლიო ატლასი','nino':'ნინო სურგულაძე | Nino Surguladze','houses':'მსოფლიოს საოპერო თეატრები','events':'საოპერო რეპერტუარი','singers':'ოპერის მომღერლები','news':'ოპერის სიახლეები','reviews':'საოპერო სპექტაკლების რეცენზიები','map':'საოპერო თეატრების მსოფლიო რუკა','calendar':'ოპერის კალენდარი','videos':'ოპერის ვიდეოარქივი'}
descriptions={
'home':'ნინო სურგულაძე და მსოფლიო ოპერა — მომღერლების ბიოგრაფიები, თეატრები, რეპერტუარი, კალენდარი და რეცენზიები ქართულად, ინგლისურად და იტალიურად.',
'nino':'ნინო სურგულაძე (Nino Surguladze) — ქართველი მეცო-სოპრანოს ბიოგრაფია, საოპერო როლები, ჯილდოები, ფოტოები, ვიდეოჩანაწერები და რეცენზიები.',
'houses':'თბილისის ოპერის თეატრი, ლა სკალა, მეტროპოლიტენ ოპერა და მსოფლიოს სხვა თეატრები. გაეცანით მათ ისტორიას და რეპერტუარს.',
'events':'მოძებნეთ საოპერო დადგმები ქალაქის, თეატრის, კომპოზიტორისა და თარიღის მიხედვით.',
'singers':'ქართველი და უცხოელი ოპერის მომღერლების პორტრეტები და ბიოგრაფიები. მოძებნეთ შემსრულებელი სახელის, ხმის ტიპის ან ეპოქის მიხედვით.',
'news':'საოპერო სამყაროს ახალი ამბები, პრემიერები და ქართველი მომღერლების გამოსვლები მსოფლიო სცენებზე.',
'reviews':'საოპერო დადგმების კრიტიკული შეფასებები და რეცენზიები პირველწყაროების ბმულებით.',
'map':'იპოვეთ რუკაზე მსოფლიოს საოპერო თეატრები და გაეცანით თითოეული თეატრის რეპერტუარს.',
'calendar':'ნახეთ საოპერო დადგმების პერიოდები თვეების მიხედვით. აირჩიეთ თარიღი, თეატრი და კომპოზიტორი.',
'videos':'ნინო სურგულაძის და სხვა საოპერო მომღერლების შესრულებები, არიები და ვიდეოჩანაწერების ბმულები.'}
paths={k:k+'.html' for k in labels}
paths.update(home='./',nino='nino-surguladze.html')
paths.update({'singer/'+x['id']:x['id']+'.html' for x in artists})
paths.update({'house/'+k:'theatre-'+k+'.html' for k in houses})
def a(key,text):
 return '<a href="'+paths[key]+'">'+e(text)+'</a>'
def listing(rows):
 return '<ul>'+''.join('<li>'+row+'</li>' for row in rows)+'</ul>'
mirrors=json.loads(read('archive/sources.json'))
def photo(src):
 if src in mirrors:return mirrors[src]
 return 'https://raw.githubusercontent.com/nino-opera/opera-atlas/main/'+src if src.startswith('images/') else src
feed=json.loads(read('programme.json'))
def events(key=None):
 # Show a selection per venue in the lightweight page. Keep every full listing in the interactive version.
 rows=[]
 cutoff=max(feed['checked'].values())
 for venue in ([key] if key else houses):
  selected=[x for x in feed['events'] if x['h']==venue and x['e']>=cutoff]
  selected.sort(key=lambda x:(max(x['s'],cutoff),x['e']))
  rows.extend(selected[:30 if key else 5])
 def item(x):
  day=x['s']+(' – '+x['e'] if x['e']!=x['s'] else '')+' '+x.get('time','')
  return e(day.strip()+' · '+x['t']+' · ')+a('house/'+x['h'],houses[x['h']]['n'])
 return '<p>შერჩეული ღონისძიებები · '+e(cutoff)+'</p>'+listing(item(x) for x in sorted(rows,key=lambda x:x['s']))
template=read('index.html').replace('v=40','v=41')
tours=json.loads(re.search(r'^const tours=(.*);$',read('app.js'),re.M)[1])
template=re.sub(r'<!--search-links-->.*?<!--/search-links-->','',template,flags=re.S)
template=re.sub(r'(<meta name="viewport"[^>]+>).*?(?=<link rel="stylesheet")',r'\1@META@',template,flags=re.S)

nav=listing(a(k,v) for k,v in labels.items())
links='<!--search-links--><details><summary>გვერდები · Pages · Pagine</summary>'+nav+'</details><!--/search-links-->'

template=template.replace('<section id="lite" class="section">','<section id="lite" class="section">'+links)
lite=template[template.index('<section id="lite"'):template.index('<footer>')]
bodies={'events':events(),'calendar':events(),'singers':listing(a('singer/'+x['id'],x['name']['ka']+' · '+x['name']['en']) for x in artists)}
bodies['houses']=listing(a('house/'+k,data['cities'][h['c']]['ka']+' · '+h['n']) for k,h in houses.items())
bodies['map']=bodies['houses']
n=data['nino']
bodies['nino']=''.join('<h2>'+e(x['h']['ka'])+'</h2><p>'+e(x['p']['ka'])+'</p>' for x in n['bio'])
for key in ['reviews','news']:
 bodies[key]=listing(e(x['d']+' · '+x['t']['ka']) for x in data[key])
bodies['videos']=listing(e(x['t']['ka']) for x in n['videos'])+a('nino',labels['nino'])
people={}
for x in artists:
 key='singer/'+x['id']
 if key=='singer/nino-surguladze':continue
 labels[key]=x['name']['ka']+' | '+x['name']['en']
 descriptions[key]=x['blurb']['ka']
 bodies[key]=('<p>'+e(x['country']['ka'])+'</p>' if x.get('country',{}).get('ka') else '')+a('singers',labels['singers'])
 people[key]={'@type':'Person','name':x['name']['ka'],'alternateName':x['name']['en']}
 if x.get('img') and x['img'].get('src'):people[key]['image']=urljoin(root,photo(x['img']['src']))
 g=x.get('guide')
 if g:
  from urllib.parse import quote
  guide='<h2>მოსასმენი გზამკვლევი</h2><p>'+e(g['voice']['ka']+' · '+g['composer']['ka']+' — '+g['opera'])+'<br>პარტია: '+e(g['role']['ka'])+'<br>არია ან სცენა: '+e(g['aria']['ka'])+'</p><p><a href="'+e(g['source'])+'">წყარო</a> · <a href="https://www.youtube.com/results?search_query='+quote(g['search'])+'">მოძებნეთ შესრულება YouTube-ზე</a></p>'
  bodies[key]=guide+bodies[key]
people['nino']={'@type':'Person','name':'ნინო სურგულაძე','alternateName':'Nino Surguladze','image':urljoin(root,photo(n['img']))}
for k,h in houses.items():
 key='house/'+k
 labels[key]=('თბილისის ოპერისა და ბალეტის თეატრი | ' if k=='tbs' else data['cities'][h['c']]['ka']+' · ')+h['n']
 descriptions[key]=history[k]['ka']
 bodies[key]=events(k)+a('houses',labels['houses'])
 if k in tours:
  label='360° · თეატრის სახურავი' if k=='tre' else 'შენობის ისტორია' if k=='tbs' else 'ვიდეო კულისებიდან' if k in ('eno','met','oam') else 'ვიდეოტური' if 'youtube.com' in tours[k] else 'ვირტუალური ტური'
  bodies[key]='<p><a href="'+e(tours[k])+'">'+label+'</a></p>'+bodies[key]
# Native links and photos remain usable if the interactive app cannot start.
def picture(src, label, credit=''):
 return '<figure><a href="'+e(src)+'"><img loading="lazy" src="'+e(src)+'" alt="'+e(label)+'"></a><figcaption>'+e(label)+' '+credit+'</figcaption></figure>'
for artist in artists:
 key='singer/'+artist['id']
 if key not in people:continue
 im=artist.get('img')
 def source(href,label):
  return '<a href="'+e(href)+'">'+e(label)+'</a>' if href else e(label)
 if not im or not im.get('src'):continue
 credit=source(im.get('file'),im.get('author',''))+' · '+source(im.get('lic_u'),im.get('lic',''))
 bodies[key]=picture(photo(im['src']),labels[key],credit)+bodies[key]
bodies['nino']=picture(photo(n['img']),labels['nino'])+bodies['nino']
bodies['nino']+='<h2>ფოტოგალერეა</h2>'+''.join(picture(photo(item['src']),(item.get('c') or item['alt'])['ka']) for item in n['gallery'])
bodies['nino']+='<h2>'+e(n['rev']['title']['ka'])+'</h2>'+''.join(picture(photo(item['img']),item['cap']['ka'])+''.join('<blockquote>'+e(q['t'].get('ka') or q['o'])+'<br><cite>'+e(q['a']+' · '+q['s'])+'</cite></blockquote>' for q in item['q']) for item in n['rev']['cards'])
# Press archive is also rendered as searchable text without JavaScript.
def press_archive(archive):
 if not archive:return ''
 out='<section class="press-archive" id="nino-press-reviews"><h2>'+e(archive['title']['ka'])+'</h2><p>'+e(archive['intro']['ka'])+'</p>'
 for group in archive['groups']:
  out+='<h3>'+e(group['title']['ka'])+'</h3><div class="press-list">'
  for r in group['entries']:
   article='<article class="tile press-review"><h4>'+e(r['byline'])+'</h4>'
   if r.get('context'):article+='<p class="press-meta">'+e(r['context']['ka'])+'</p>'
   if r.get('posted'):article+='<p class="press-meta">პოსტი · '+e(r['posted'])+'</p>'
   article+='<blockquote>'+''.join('<p>'+e(p)+'</p>' for p in r['text']['ka'].split('\n\n'))+'</blockquote>'
   if r.get('note'):article+='<p class="press-meta">'+e(r['note']['ka'])+'</p>'
   if r.get('url','').startswith(('http://','https://')):article+='<p><a href="'+e(r['url'])+'" target="_blank" rel="noopener noreferrer">წყარო</a></p>'
   if r.get('original') and r.get('originalLanguage')!='ka':article+='<details><summary>ორიგინალი ('+e(r['originalLanguage'].upper())+')</summary><p lang="'+e(r['originalLanguage'])+'">'+e(r['original'])+'</p></details>'
   out+=article+'</article>'
  out+='</div>'
 return out+'</section>'
press=press_archive(n.get('press'))
bodies['nino']+=press
bodies['reviews']+=press

hall=''
for path,author,caption in re.findall(r"\{path:'([^']+)',author:'([^']+)',ka:'([^']+)'",read('app.js')):
 credit='<a href="https://commons.wikimedia.org/wiki/File:'+e(path.split('/')[-1])+'">'+e(author)+'</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>'
 hall+=picture(photo('https://upload.wikimedia.org/wikipedia/commons/'+path),caption,credit)
assert hall
bodies['house/tbs']='<h2>თეატრის ინტერიერი</h2>'+hall+'<h2>რეპერტუარი</h2>'+bodies['house/tbs']
for k,photos in json.loads(read('halls/credits.json')).items():
 key='house/'+k
 cards=''
 for item in photos:
  credit=source(item['source'],item['author'])+' · '+source(item['terms'],item['license'])
  cards+=picture(item['file'],labels[key],credit)
 bodies[key]='<h2>თეატრის ინტერიერი</h2>'+cards+'<h2>რეპერტუარი</h2>'+bodies[key]
urls=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
files=[]
for key,title in labels.items():
 if programme_only and key not in ('events','calendar') and not key.startswith('house/'):
  continue
 path=paths[key]
 canonical=urljoin(root,path)
 ET.SubElement(ET.SubElement(urls,'url'),'loc').text=canonical
 desc=descriptions[key]
 page=template
 if key!='home':
  page=page.replace(lite,'<section id="lite" class="section"><h1>'+e(title)+'</h1><p>'+e(desc)+'</p>'+bodies[key]+nav+'</section>')
  page=page.replace('</section><footer>', '<a class="cta" href="'+path+'">სრული ვერსია · Full site · Versione completa</a></section><footer>')
 meta='<title>'+e(title)+' | Opera Atlas</title><meta name="description" content="'+e(desc[:210])+'"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="'+canonical+'">'
 props={'og:title':title+' | Opera Atlas','og:type':'website','og:url':canonical,'og:description':desc[:210],'og:site_name':'Opera Atlas'}
 schema={'@context':'https://schema.org','@type':'WebPage','url':canonical,'name':title,'inLanguage':'ka'}
 if key.startswith('house/'):
  h=houses[key.split('/')[1]]
  schema['mainEntity']={'@type':'PerformingArtsTheater','name':h['n'],'url':canonical,'address':{'@type':'PostalAddress','addressLocality':data['cities'][h['c']]['ka']}}
 if key in people:
  schema['mainEntity']=people[key]
  if people[key].get('image'):props['og:image']=people[key]['image']
 if key=='home':schema.update({'@type':'WebSite','name':'Opera Atlas','inLanguage':['ka','en','it']})
 props.setdefault('og:image',root+'identity/share.jpg')
 props['og:image:alt']=title if key in people else 'Opera Atlas'
 meta+='<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="identity/atlas-180.png"><link rel="icon" type="image/png" href="identity/atlas-192.png"><meta name="theme-color" content="#190f1a"><meta name="apple-mobile-web-app-title" content="Opera Atlas"><meta name="apple-mobile-web-app-capable" content="yes">'
 meta+='<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="'+e(props['og:image'])+'">'
 meta+=''.join('<meta property="'+k+'" content="'+e(v)+'">' for k,v in props.items())
 meta+='<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')+'</script>'
 out='index.html' if key=='home' else path
 Path(out).write_text(page.replace('@META@',meta),encoding='utf8')
 files.append(out)
if programme_only:
 print('Updated programme pages:',len(files))
 sys.exit(0)
ET.indent(urls)
ET.ElementTree(urls).write('sitemap.xml',encoding='utf-8',xml_declaration=True)
print(len(files), 'pages')
Path('sitemap.txt').write_text(''.join(item.find('loc').text+'\n' for item in urls),encoding='utf8')
