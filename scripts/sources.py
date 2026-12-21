import requests,bs4,concurrent.futures as cf,re
from urllib.parse import urljoin
from datetime import date
today=date.today()
y=today.year-(today.month<8)
urls=dict(met='www.metopera.org/season/calendar/',car='www.carnegiehall.org/Calendar',roh='www.rbo.org.uk/tickets-and-events?venue=main-stage',eno='www.eno.org/whats-on/',wso='www.wiener-staatsoper.at/en/calendar/',sca=f'www.teatroallascala.org/en/season/{y}-{y+1}.html',reg='www.teatroregio.torino.it/en',tbs='www.opera.ge/geo/playbill',rgb='www.staatstheater-regensburg.de/premieren/tanz-schauspiel-musiktheater-junges-theater-konzert.html',onp=f'www.operadeparis.fr/en/programme/season-{y%100}-{(y+1)%100}/shows-opera',tre='www.teatroreal.es/en/temporada/proxima-temporada/opera',orw=f'www.operaliege.be/programmation-{y}-{y+1}/',oa='opera.org.au/whats-on/')
headers={'User-Agent':'OperaAtlas/1.0 (https://github.com/nino-opera/opera-atlas-v2)'}
def get(u):
 r=requests.get(u,headers=headers,timeout=25)
 r.raise_for_status()
 return bs4.BeautifulSoup(r.content,'html.parser',from_encoding='utf-8')
import json
from urllib.parse import urlparse
from datetime import timedelta
from pathlib import Path
import unicodedata,calendar

def norm(x):
 return ''.join(c for c in unicodedata.normalize('NFD',x.casefold()) if c.isalnum())

def text(n):
 return ' '.join(n.get_text(' ',strip=True).split())

def parse_date(day,month,year):
 return date(int(year)%100+2000,list(calendar.month_abbr).index(month.title()[:3]),int(day))

def period(raw):
 raw=re.sub(r',\s*',' ',raw)
 m=re.search(r'(?:(\d{1,2})(?: +([a-zA-Z]{3,9}))?(?: +(20\d\d))? *(?:to|[-–—]) *)?(\d{1,2}) +([a-zA-Z]{3,9}) +(20\d\d|\d\d)\b',raw,re.I)
 if not m:return None
 a,b,c,d,e,f=m.groups()
 end=parse_date(d,e,f)
 start=parse_date(a,b or e,c or f) if a else end
 if not c and start>end:start=start.replace(year=start.year-1)
 return start,end

def collect(k):
 url='https://'+urls[k]
 s=get(url) if k!='car' else None
 out=[]
 def add(title,dates,u,venue=k,composer=''):
  if not dates or not title:return
  start,end=dates
  if not (today<=end<=today+timedelta(days=550) and 0<=(end-start).days<=240):return
  title=' '.join(title.split())
  u=urljoin(url,u.strip())
  if urlparse(u).scheme!='https' or urlparse(u).hostname.removeprefix('www.')!=urlparse(url).hostname.removeprefix('www.'):return
  if not 2<=len(title)<=135:return
  out.append(dict(h=venue,s=start.isoformat(),e=end.isoformat(),t=title,c=composer,u=u))
 if k=='wso':
  for a in s.select('a[href*="/calendar/detail/"]'):
   m=re.search(r'/(20\d\d-\d\d-\d\d)/?$',(a["href"] if a else url))
   if m and (a.find_parent('tr') or a.select_one('h2.event-title')):
    day=date.fromisoformat(m[1])
    add(text(a),(day,day),(a["href"] if a else url))
 if k=='sca':
  for n in s.select('article'):
   a=n.select_one('a[href*="/opera/"],a[href*="/ballet/"]')
   if a:add(next(n.stripped_strings),period(text(n)),(a["href"] if a else url))
 if k=='eno':
  for n in s.select('article.card--event'):
   a=n.select_one('a[href*="/events/"]')
   if a and 'London Coliseum' in text(n):
    add(text(a).removeprefix('Find out more about ') or next(n.stripped_strings),period(text(n)),(a["href"] if a else url))
 if k=='reg':
  for n in s.select('.view-group .views-row'):
   a=n.select_one('a[href]')
   if not n.time or 'Opera & Ballet' not in text(n):continue
   day=date.fromisoformat(n.time['datetime'][:10])
   add(list(n.stripped_strings)[-1],(day,day),(a["href"] if a else url))
 if k=='tbs':
  months='იან თებ მარ აპრ მაი ივნ ივლ აგვ სექ ოქტ ნოე დეკ'.split()
  for n in s.select('.season.active .tab-pane-block'):
   season=' '.join(n.find_parent(class_='season')['class'])
   yy=re.search(r'season-(20\d\d)-(20\d\d)',season)
   v=list(n.stripped_strings)
   if not yy or len(v)<7 or v[2][:3] not in months or not v[1].isdigit():continue
   month=months.index(v[2][:3])+1
   day=date(int(yy[1 if month>=8 else 2]),month,int(v[1]))
   a=n.select_one('a[href*="playbillinner"]')
   if a:add(v[4],(day,day),'/'+a['href'].lstrip('/'),composer=v[5] if ':' not in v[5] else '')
 if k=='tre':
  for n in s.select('a[href*="/show/"]'):
   if n.select_one('.title') and n.select_one('.date'):
    add(text(n.select_one('.title')),period(text(n.select_one('.date'))),n['href'],composer=text(n.select_one('.position')) if n.select_one('.position') else '')
 if k=='rgb':
  for a in s.select('a.performanceLink'):
   m=re.search('back=day-(\\d{6})',(a["href"] if a else url))
   if not m or 'Bismarckplatz' not in text(a.find_parent(class_='row')):continue
   v=m[1]
   day=date(2000+int(v[4:]),int(v[2:4]),int(v[:2]))
   add(a.get_text(strip=True),(day,day),'/'+a['href'].removeprefix('./'))
 if k=='oa':
  for n in s.select('.production.row'):
   a=n.select_one('a[href*="/productions/"]')
   v=list(n.stripped_strings)
   if not a or len(v)<2:continue
   city='oa' if 'Sydney Opera House' in v[1] else 'oam' if 'Arts Centre Melbourne' in v[1] else None
   if not city:continue
   dates=' '.join(v[1].split()).split(',',1)[-1].strip()
   if not re.fullmatch(r'\d{1,2} [a-zA-Z]+(?: *[-–] *\d{1,2} [a-zA-Z]+)?',dates):continue
   # A yearless range requires confirmation on the production page.
   detail=get(a['href'])
   years=set(re.findall(r'\b20\d\d\b',' '.join(text(el) for el in detail.select('main time,main .date,main .dates'))))
   print('AU',v[0],dates,years,[x[:100] for x in detail.stripped_strings if '2027' in x][:3])
   if len(years)==1:add(v[0],period(dates+' '+next(iter(years))),a['href'],city)
 if k=='roh':
  for title in s.select('h2'):
   p=title.parent
   if 'Main Stage' in text(p):
    add(text(title),period(text(p)),url)
 if k=='car':
  r=requests.get(urljoin(url,'/sitemap.xml'),headers=headers,timeout=50)
  r.raise_for_status()
  for u in re.findall('<loc>(.*?)</loc>',r.text):
   m=re.fullmatch(r'https://www.carnegiehall.org/Calendar/(20\d\d)/(\d\d)/(\d\d)/([A-Za-z0-9-]+)-\d{4}[AP]M/?',u)
   if m:
    day=date(*map(int,m.groups()[:3]))
    if day<=today+timedelta(days=60):add(m[4].replace('-',' '),(day,day),u)
 if k=='orw':
  months='janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()
  for t in s.find_all(string=re.compile('→.*20[23]')):
   p=t.parent
   if 'janvier' in t:print('LIEGE',[(el.name,el.get('class'),list(el.stripped_strings)[:4]) for el in list(p.parents)[:3]][:3])
   dates=t.strip().replace('→','-')
   for i,m in enumerate(months):dates=dates.replace(m,calendar.month_abbr[i+1])
   for block in list(p.parents)[:4]:
    title=block.select_one('h2,h3,h4')
    if title and len(text(block))<420:
     add(text(title),period(dates),url)
     break
 if k=='onp':
  root='https://www.operadeparis.fr'
  r=requests.get(root+'/sitemap.xml',headers=headers,timeout=20)
  links=re.findall('<loc>(.*?)</loc>',r.text)
  print('PARIS',r.status_code,len(links),links[:2])
  season=f'/en/season-{y%100}-{(y+1)%100}/'
  for u in [x for x in links if x.startswith(root+season+'opera/')][:22]:
   page=get(u)
   if page.h1:
    for t in page.find_all(string=re.compile('from .*20[23]',re.I)):
     if len(t)<78:add(text(page.h1),period(' '.join(t.split())),u)
 if k=='met':
  for n in s.select('script[type="application/ld+json"]'):
   for x in json.loads(n.text).get('itemListElement',[]):
    item=x.get('item',x)
    if 'startDate' in item and 'Metropolitan Opera House' in str(item.get('location')):
     day=date.fromisoformat(item['startDate'][:10])
     add(item['name'],(day,day),item.get('url',url))
 return out

def run(k):
 try:
  rows=collect(k)
  print('SOURCE',k,len(rows),[(x['s'],x['e'],x['t']) for x in rows][:5])
  return rows
 except Exception as e:
  print('SKIP',k,str(e)[:180])
  return []

def main():
 path=Path('programme.json')
 old=json.loads(path.read_text()) if path.exists() else {'events':[],'checked':{}}
 current=[x for x in old['events'] if x['e']>=today.isoformat()]
 checked=old['checked']
 with cf.ThreadPoolExecutor(5) as pool:
  for batch in pool.map(run,urls):
   for x in batch:
    checked[x['h']]=today.isoformat()
    x['seen']=today.isoformat()
    # A run may be rescheduled, but distinct single performances must be kept.
    current=[a for a in current if not (a['h']==x['h'] and norm(a['t'])==norm(x['t']) and
       (a['s']==x['s'] or (a['u']==x['u'] and a['s']!=a['e'] and x['s']!=x['e'])))]
    current.append(x)
 assert any(v==today.isoformat() for v in checked.values()),'No fresh listings'
 current.sort(key=lambda x:(x['s'],x['h'],x['t']))
 print('SUMMARY',len(current),checked)
 assert all(x['h'] in json.loads(Path('data.json').read_text())['houses'] for x in current)
 path.write_text(json.dumps(dict(events=current,checked=checked,links={**{k:'https://'+u for k,u in urls.items()},'oam':'https://'+urls['oa']}),ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':main()
