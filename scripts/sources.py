import requests,bs4,concurrent.futures as cf,re
from urllib.parse import urljoin
from datetime import date
today=date.today()
y=today.year-(today.month<8)
urls=dict(met='operawire.com/lisette-orospesa-asmik-grigorian-lise-davidsen-rolando-villazon-michael-fabiano-brian-jagde-ailyn-perez-aigul-akhmetshina-star-in-metropolitan-operas-2026-27-season/',car='www.carnegiehall.org/Calendar',roh='www.rbo.org.uk/tickets-and-events?venue=main-stage',eno='www.eno.org/whats-on/',wso='www.wiener-staatsoper.at/en/calendar/',sca=f'www.teatroallascala.org/en/season/{y}-{y+1}.html',reg='www.teatroregio.torino.it/en',tbs='www.opera.ge/geo/playbill',rgb='www.staatstheater-regensburg.de/premieren/tanz-schauspiel-musiktheater-junges-theater-konzert.html',onp=f'www.operadeparis.fr/en/programme/season-{y%100}-{(y+1)%100}/shows-opera',tre='www.teatroreal.es/en/temporada/proxima-temporada/opera',orw=f'www.operaliege.be/programmation-{y}-{y+1}/',oa='opera.org.au/whats-on/')
headers={'User-Agent':'OperaAtlas/1.0 (https://github.com/nino-opera/opera-atlas-v2)'}
def get(u):
 r=requests.get(u,headers=headers,timeout=25)
 r.raise_for_status()
 return bs4.BeautifulSoup(r.content,'html.parser',from_encoding='utf-8')
import json,time
from urllib.parse import urlparse
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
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
 if e.title()[:3] not in calendar.month_abbr or (b and b.title()[:3] not in calendar.month_abbr):return None
 end=parse_date(d,e,f)
 start=parse_date(a,b or e,c or f) if a else end
 if not c and start>end:start=start.replace(year=start.year-1)
 return start,end

def collect(k):
 url='https://'+urls[k]
 s=get(url) if k not in ('car','onp','wso') else None
 out=[]
 def shop(page,base,host,path):
  found=set()
  for a in page.select('a[href]'):
   target=urljoin(base,a['href'])
   parsed=urlparse(target)
   if parsed.scheme=='https' and parsed.netloc==host and parsed.path.startswith(path) and not re.search('sold out|not available',text(a),re.I):
    found.add(target)
  if len(found)==1:out[-1]['ticket']=found.pop()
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
  # One official month per request. Ignore recommendations outside that month.
  for offset in range(3):
   year,month0=divmod(today.year*12+today.month-1+offset,12)
   month=month0+1
   source=f'{url}{year}/{calendar.month_name[month].lower()}/'
   try:page=get(source)
   except requests.RequestException as exc:
    print('::warning::Vienna',source,str(exc)[:140])
    continue
   listings={}
   for a in page.select('a[href*="/calendar/detail/"]'):
    m=re.search(r'/(20\d\d-\d\d-\d\d)/?$',a['href'])
    row=a.find_parent('tr')
    heading=a.select_one('h2.event-title')
    if not m or not (row or heading):continue
    try:day=date.fromisoformat(m[1])
    except ValueError:continue
    if (day.year,day.month)!=(year,month) or day<today:continue
    title=text(heading or a)
    if not title:continue
    before=len(out)
    add(title,(day,day),a['href'])
    if len(out)==before:continue
    item=out.pop()
    # Stop before reaching a container shared by separate performances.
    for block in ([row] if row else list(a.parents)[:5]):
     if len(block.select('a[href*="/calendar/detail/"] h2.event-title'))>1:break
     clock=re.match(r'^(?:[01]\d|2[0-3]):[0-5]\d\b',text(block))
     if not clock:
      clock=re.search(r'(?<!\d)(?:[01]\d|2[0-3]):[0-5]\d(?=\s*[-–—]\s*\d\d?:\d\d)',text(block))
     if clock:
      item['time']=clock[0]
      break
    listings.setdefault(item['u'],{}).setdefault(item.get('time'),item)
   for variants in listings.values():
    if len(variants)>1:variants.pop(None,None)
    out.extend(variants.values())
   print('Vienna month',year,month,len(listings),'productions by date')
  print('Vienna start times',sum('time' in item for item in out))
 if k=='sca':
  for n in s.select('article'):
   a=n.select_one('a[href*="/opera/"],a[href*="/ballet/"]')
   if a and n.select_one('.card__title') and n.select_one('.card__time'):add(text(n.select_one('.card__title')),period(text(n.select_one('.card__time'))),a['href'])
 if k=='eno':
  for n in s.select('article.card--event'):
   a=n.select_one('a[href*="/events/"]')
   if a and 'London Coliseum' in text(n):
    add(text(a).removeprefix('Find out more about ') or next(n.stripped_strings),period(text(n)),a['href'])
 if k=='reg':
  for n in s.select('.view-group .views-row'):
   a=n.select_one('a[href]')
   if not n.time or 'Opera & Ballet' not in text(n):continue
   day=date.fromisoformat(n.time['datetime'][:10])
   add(list(n.stripped_strings)[-1],(day,day),a['href'] if a else url)
  season=f'/en/opera-e-balletto-{y}-{y+1}/'
  for path in dict.fromkeys(a['href'] for a in s.select('a[href]') if a['href'].startswith(season)):
   try:page=get(urljoin(url,path))
   except requests.RequestException:continue
   if not page.h1:continue
   for node in page.select('var.atc_date_start'):
    raw=text(node)
    if not re.fullmatch(r'20\d\d-\d\d-\d\d \d\d:\d\d:\d\d',raw):continue
    day=date.fromisoformat(raw[:10])
    before=len(out)
    add(text(page.h1),(day,day),path)
    if len(out)>before:
     out[-1]['time']=raw[11:16]
     shop(page,url,'teatroregiotorino.vivaticket.it','/eng/event/')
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
   if a:
    before=len(out)
    add(v[4],(day,day),'/'+a['href'].lstrip('/'),composer=v[5] if ':' not in v[5] else '')
    if len(out)==before:continue
    for ticket in n.select('a[href]'):
     href=urljoin(url,ticket['href'])
     if urlparse(href).scheme=='https' and urlparse(href).hostname in ('tkt.ge','www.tkt.ge','biletebi.ge','www.biletebi.ge'):
      out[-1]['ticket']=href
      break
    if out[-1]['s']==day.isoformat() and re.fullmatch(r'\d\d:\d\d',v[6]):out[-1]['time']=v[6]
 if k=='tre':
  for n in s.select('a[href*="/show/"]'):
   if n.select_one('.title') and n.select_one('.date'):
    ends=[period(text(x)) for x in n.select('.date span')]
    if not ends or not all(ends):continue
    add(text(n.select_one('.title')),(ends[0][0],ends[-1][1]),n['href'],composer=text(n.select_one('.position')) if n.select_one('.position') else '')
  for row in out:
   try:page=get(row['u'])
   except requests.RequestException:continue
   candidates={urljoin(row['u'],a['href']) for a in page.select('a[href]') if text(a).lower()=='buy your tickets'}
   if len(candidates)==1:
    ticket=candidates.pop()
    if ticket.startswith('https://tickets.teatroreal.es/selection/event/date') and 'productId=' in ticket:row['ticket']=ticket
 if k=='rgb':
  for a in s.select('a.performanceLink'):
   m=re.search('back=day-(\\d{6})',a['href'])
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
   if not a['href'].startswith('https://opera.org.au/productions/'):continue
   try:detail=get(a['href'])
   except requests.RequestException:continue
   years=set(re.findall(r'\b20\d\d\b',' '.join(text(el) for el in detail.select('main time,main .date,main .dates'))))
   if years:
    span=period(dates+' '+max(years))
    if span and all(str(d.year) in years for d in span):
     before=len(out)
     add(v[0],span,a['href'],city)
     if len(out)>before:shop(detail,a['href'],'opera.org.au','/buy-tickets/purchase/')
 if k=='roh':
  for title in s.select('h2'):
   p=title.parent
   if 'Main Stage' in text(p):
    add(text(title),period(text(p)),url)
 if k=='car':
  sess=requests.Session()
  sess.mount('https://',HTTPAdapter(max_retries=Retry(total=2,backoff_factor=1,status_forcelist=[502,503,504])))
  r=sess.get(urljoin(url,'/sitemap.xml'),headers=headers,timeout=32)
  r.raise_for_status()
  for u in re.findall('<loc>(.*?)</loc>',r.text):
   m=re.fullmatch(r'https://www.carnegiehall.org/Calendar/(20\d\d)/(\d\d)/(\d\d)/([A-Za-z0-9-]+)-\d{4}[AP]M/?',u)
   if m:
    day=date(*map(int,m.groups()[:3]))
    if today<=day<=today+timedelta(days=365):
     add(m[4].replace('-',' '),(day,day),u)
     clock=re.search(r'-(\d{2})(\d{2})([AP])M/?$',u)
     if clock and out and out[-1]['u']==u:
      out[-1]['time']=f"{int(clock[1])%12+(12 if clock[3]=='P' else 0):02d}:{clock[2]}" 
 if k=='orw':
  months='janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()
  for t in s.find_all(string=re.compile('→.*20[23]')):
   p=t.parent
   dates=t.strip().replace('→','-')
   for i,m in enumerate(months):dates=dates.replace(m,calendar.month_abbr[i+1])
   block=p.find_parent(class_='item-content')
   if not block:continue
   v=list(block.stripped_strings)
   if len(v)>=4 and v[0]=='Opéra':
    add(v[2],period(dates),url,composer=v[1])
 if k=='onp':
  root='https://www.operadeparis.fr'
  r=requests.get(root+'/sitemap-en.xml',headers=headers,timeout=20)
  links=re.findall('<loc>(.*?)</loc>',r.text)
  r.raise_for_status()
  season=f'/en/season-{y%100}-{(y+1)%100}/'
  choices=[x for x in links if x.startswith(root+season+'opera/')]
  if y==2026:
   choices=list(dict.fromkeys(choices+[root+season+'opera/'+name for name in ('don-giovanni','idomeneo','lelisir-damore','turandot','il-trovatore','romeo-et-juliette','werther','katia-kabanova','la-clemenza-di-tito')]))
  for u in choices[:50]:
   try:page=get(u)
   except requests.RequestException:continue
   if not page.title:continue
   title=text(page.title).split(' - ')[0].strip()
   dates=[' '.join(t.split()) for t in page.stripped_strings if len(t)<85 and re.search(r'from .*20[23]',t,re.I)]
   for t in dates[:1]:add(title,period(t),u)
 if k=='met':
  titles=['Silent Night','Eric and Dominique Laffont Competition','Diamond Jubilee: 60 Years at Lincoln Center','Symphony No. 8','La Bohème','Tosca','Samson Et Dalila','The Magic Flute','Maria Stuarda','Otello','Aida','Manon','Der Rosenkavalier','Parsifal']
  previous=''
  for p in s.select('article p,.entry-content p'):
   line=text(p)
   if 'Screening Date' in line:previous='';continue
   if not re.search('Performance Dates? *:',line,re.I):
    previous+=' '+line
    continue
   context=previous+' '+re.split('Performance Dates? *:',line,flags=re.I)[0]
   title=max(titles,key=lambda t:context.casefold().rfind(t.casefold()))
   if title.casefold() not in context.casefold():title=None
   previous=''
   if not title:continue
   match=re.search(r'([A-Za-z]+)\.? (\d+)(?:, (20\d\d))? *[-–] *(?:([A-Za-z]+)\.? )?(\d+), (20\d\d)',line)
   if not match:
    single=re.search(r'([A-Za-z]+)\.? (\d+), (20\d\d)$',line)
    if single:
     m,d,yr=single.groups()
     day=parse_date(d,m,yr)
     add(title,(day,day),url)
   if match:
    b,a,c,e,d,f=match.groups()
    add(title,(parse_date(a,b,c or f),parse_date(d,e or b,f)),url)
 return out

def run(k):
 try:
  rows=collect(k)
  print('SOURCE',k,len(rows),[(x['s'],x['e'],x['t']) for x in rows][:5])
  return rows
 except Exception as e:
  print('SKIP',k,str(e)[:180])
  return []

def cancelled(item):
 return re.search(r'\b(cancelled|canceled|postponed|annulé|abgesagt|annullato|გაუქმებული)\b',item['t'],re.I)

def main():
 path=Path('programme.json')
 old=json.loads(path.read_text()) if path.exists() else {'events':[],'checked':{}}
 current=[x for x in old['events'] if not cancelled(x) and x['e']>=(today-timedelta(days=90)).isoformat()]
 refreshed=set()
 checked=old['checked']
 with cf.ThreadPoolExecutor(5) as pool:
  for batch in pool.map(run,urls):
   for x in batch:
    if cancelled(x):
     name=norm(re.sub(r'(?i)^(cancelled|canceled|postponed) +','',x['t']))
     current=[a for a in current if (a['h'],a['s'],norm(a['t']))!=(x['h'],x['s'],name)]
     continue
    refreshed.add(x['h'])
    checked[x['h']]=today.isoformat()
    x['seen']=today.isoformat()
    # A run may be rescheduled, but distinct single performances must be kept.
    current=[a for a in current if not (a['h']==x['h'] and norm(a['t'])==norm(x['t']) and
       ((a['s']==x['s'] and (not a.get('time') or not x.get('time') or a['time']==x['time'])) or (a['u']==x['u'] and a['s']!=a['e'] and x['s']!=x['e'])))]
    current.append(x)
 for key in checked.keys()-refreshed:
  print('::warning::No fresh listings for '+key+'; retained previous dates')
 assert refreshed,'No fresh listings'
 # Allow incomplete responses, but do not advertise a missing date indefinitely.
 vienna_months={x['s'][:7] for x in current if x['h']=='wso' and x['seen']==today.isoformat()}
 current=[x for x in current if (x['h']=='wso' and x['s'][:7] not in vienna_months) or x['h'] not in refreshed or x['e']<today.isoformat() or
          x['seen']>=(today-timedelta(days=3)).isoformat()]
 current.sort(key=lambda x:(x['s'],x['h'],x['t']))
 print('SUMMARY',len(current),checked)
 houses=json.loads(Path('data.json').read_text())['houses']
 assert all(x['h'] in houses for x in current)
 path.write_text(json.dumps(dict(updatedAt=int(time.time()),events=current,checked=checked,links={**{k:'https://'+u for k,u in urls.items()},'oam':'https://'+urls['oa']}),ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':main()
